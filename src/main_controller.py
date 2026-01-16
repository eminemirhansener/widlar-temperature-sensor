import sys
import serial
from PySide6.QtWidgets import QMainWindow, QApplication
from PySide6.QtCore import QThread, Signal
from collections import deque
from ui_main_window import UI_MainWindow
from calibration_controller import CalibrationController
from sensor_worker import SensorWorker, sensor_interface
from spectrum_controller import SpectrumController

class MainWindowController(QMainWindow, UI_MainWindow, sensor_interface):

    """
    Main controller for the Widlar Temperature Sensing GUI application.
    Manages sensor data reading, plotting, and window interactions.
    """

    # Signal for emitting live filtered data and reference temperature to calibration window
    live_data_signal = Signal(float, float) 

    def __init__(self):
        super().__init__()

        self.setupUI(self)
        self.setup_signals()

        self.load_com_ports()

        # Data Containers for Plotting
        self.max_points = 200
        
        self.unfiltered_data_y = deque(maxlen=self.max_points)
        self.filtered_data_y = deque(maxlen=self.max_points)
        self.ref_temperature_data_y = deque(maxlen=self.max_points)
        self.cal_temperature_data_y = deque(maxlen=self.max_points)

        self.calibration_window = None

        self.spectrum_window = None

        self.worker_thread = None
        self.worker = None

    # Signal Slot Connections
    def setup_signals(self):

        # start button signal
        self.start_button.clicked.connect(self.handle_start_button_click)

        # reload button signal
        self.reload_button.clicked.connect(self.handle_reload_button_click)

        # combobox signal
        self.port_select_combobox.currentTextChanged.connect(self.handle_port_selection_change)

        # Calibration Window Button
        self.calibration_menu_button.clicked.connect(self.show_calibration_window)

        # Spectrum Window Button
        self.spectrum_button.clicked.connect(self.show_spectrum_window)

    def apply_new_calibration(self, coeffs):
        """
        Applies new calibration coefficients received from the calibration window.
        :param coeffs: List of polynomial coefficients for temperature calibration.
        """
        self.current_coeffs = coeffs
        print(f"New coefficients applied: {coeffs}")

    # Load COM Ports to Combobox
    def load_com_ports(self):
        self.port_select_combobox.clear()
        portList = self.findPorts()

        if portList:
            self.port_select_combobox.addItems(portList)
            # self.MainUI.sensor_combobox.setCurrentIndex(0) # If the first index choosen by default.

        else:
            self.port_select_combobox.addItem("No port found!")
            print("controller: No port found!")
    
    def closeEvent(self, event):

        if self.spectrum_window:
            self.spectrum_window.close()
        
        if self.calibration_window:
            self.calibration_window.close()
            
        # Stop workers
        if self.worker:
            self.stop_sensor_worker()
        
        return super().closeEvent(event)

    ####################################
    ########### Slot Methods ###########
    ####################################

    # Start Button Method
    def handle_start_button_click(self):

        portVar = None

        # If thread is already working, stop.
        if self.worker_thread and self.worker_thread.isRunning():
            self.stop_sensor_worker()
            return
        
        # Port selection
        portText = self.port_select_combobox.currentText()
        if "No port found" in portText or not portText:
            self.data_display_label.setText("Error: Select a Port!")
            return

        portVar = portText.split(' ')[0]
        self.start_sensor_worker(portVar)

    
    # Start Sensor Worker
    def start_sensor_worker(self, portVar):

        print(f"Controller: Starting reading from {portVar} port.")

        # Create thread and worker
        self.worker_thread = QThread()
        self.worker = SensorWorker(portVar, BaudRate=1000000, byteSize=serial.EIGHTBITS, timeOut=2, stopbits=serial.STOPBITS_ONE)

        # Move worker to QThread
        self.worker.moveToThread(self.worker_thread)

        # Signal Slot Connections
        self.worker_thread.started.connect(self.worker.run)
        # self.worker.fast_data_ready.connect(self.handle_fast_data) -> Connected in show_spectrum_window method
        self.worker.slow_data_ready.connect(self.update_data_display)
        self.worker.error.connect(self.handle_worker_error)

        # Cleaning
        self.worker.finished.connect(self.worker_thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)

        # Start the thread
        self.worker_thread.start()
        self.start_button.setText("Stop Reading")
        self.data_display_label.setText(f"{portVar} Connected. Waiting for data flow!")


    # Stop Sensor Worker
    def stop_sensor_worker(self):
        if self.worker:
            try:
                self.worker.slow_data_ready.disconnect()
                self.worker.fast_data_ready.disconnect()
                self.worker.error.disconnect()
            except:
                pass 

            self.worker.stop()
            self.worker_thread.quit()
            self.worker_thread.wait()
            
            self.worker = None
            self.worker_thread = None
            self.data_display_label.setText("Reading Stopped")
            self.start_button.setText("Read Data")

    def update_data_display(self, data_list):
        try:
            # If not at least 3 data, return
            if len(data_list) < 3:
                return

            # Data Names
            unfiltered_data = data_list[0]
            filtered_data = data_list[1]
            ref_temp = data_list[2]
            cal_temp_arduino = data_list[3]

            if not hasattr(self, 'current_coeffs'):
                self.current_coeffs = [0.0, 0.0] # Default: y = 0x + 0

            simul_cal_temp = 0.0
            # Dynamic Temperature Calibration
            for p, c in enumerate(self.current_coeffs):
                power = (len(self.current_coeffs) - 1) - p
                simul_cal_temp += c * pow(filtered_data, power)

            if self.temp_select_checkbox.isChecked():
                cal_temp = simul_cal_temp
                temp_source_text = "PC-Cal"

            else:
                cal_temp = cal_temp_arduino
                temp_source_text = "Arduino"

            info_text = (
                        f"<b>Raw:</b> {unfiltered_data:.3f} V | <b>Filtered:</b> {filtered_data:.3f} V<br>"
                        f"<b>Reference Temperature:</b> {ref_temp:.3f} °C<br>"
                        f"<b>Source:</b> {temp_source_text} | <b>Temperature:</b> {cal_temp:.3f} °C"
                        )
            self.data_display_label.setText(info_text)

            # Emit Calibration Data
            self.live_data_signal.emit(filtered_data, ref_temp)

            # Append arrived data to container window
            self.unfiltered_data_y.append(unfiltered_data)
            self.filtered_data_y.append(filtered_data)
            self.ref_temperature_data_y.append(ref_temp)
            self.cal_temperature_data_y.append(cal_temp)

            # Plot Raw Data
            self.line_unfiltered.setData(self.unfiltered_data_y)
            self.line_filtered.setData(self.filtered_data_y)

            # Plot Temp Data
            self.line_ref_temp.setData(self.ref_temperature_data_y)
            self.line_cal_temp.setData(self.cal_temperature_data_y)

        except Exception as e:
            self.data_display_label.setText(f"ERROR: Data Type ({data_list})")

    def handle_worker_error(self, error_message):
        """
        Handles errors from the sensor worker thread, displays error message, and stops the worker.
        :param error_message: String describing the error.
        """
        print(f"An Error Occured: {error_message}")
        self.data_display_label.setText(f"HATA: {error_message}")
        self.stop_sensor_worker()

    def handle_reload_button_click(self):
        self.load_com_ports()

    def handle_port_selection_change(self, new_port_text):
        self.selected_port = new_port_text
        print(f"Controller: The selected new port: {self.selected_port}")

    def show_calibration_window(self):
        if self.calibration_window is None:
            self.calibration_window = CalibrationController(self)

            # Assign Emitted Calibration Data to a submethod
            self.live_data_signal.connect(self.calibration_window.receive_live_data)
            self.calibration_window.update_main_coeffs.connect(self.apply_new_calibration)

        self.calibration_window.show()

    def show_spectrum_window(self):
        if self.spectrum_window is None:
            self.spectrum_window = SpectrumController(self)
            if self.worker:
                self.worker.fast_data_ready.connect(self.spectrum_window.handle_fast_data)

        self.spectrum_window.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindowController()
    window.show()
    sys.exit(app.exec())