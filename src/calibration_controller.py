from PySide6.QtWidgets import QTableWidgetItem, QMessageBox
from PySide6.QtCore import Signal
import pyqtgraph.exporters
import os
import pandas as pd
import datetime
from calibration_worker import CalibrationWorker
from calibration_window import CalibrationWindow

import numpy as np

class CalibrationController(CalibrationWindow):

    """
    Controller for calibration window, handling point addition, interpolation, and signals.
    """

    # Send coeffs to main window.
    update_main_coeffs = Signal(list)

    def __init__(self, parent=None):
        super().__init__()

        self.setup_signals()

        self.x_points = []
        self.y_points = []

        self.last_coeffs = []

        self.last_filtered_raw_val = None
        self.last_ref_temp = None

        self.add_cal_point_button.setEnabled(False)
        self.add_cal_point_button.setText("Waiting for Data...")


     # Signal Slot Connections
    def setup_signals(self):

        # Close Button Signal
        self.close_button.clicked.connect(self.close)

        # Add Calibration Points Button Signal 
        self.add_cal_point_button.clicked.connect(self.handle_add_cal_point_button_click)

        # Clean Table Button Signal
        self.clean_table_button.clicked.connect(self.handle_clean_table_button_click)

        # Delete Row Button Signal
        self.delete_last_row_button.clicked.connect(self.handle_delete_last_row_button_click)

        # Save Calibratişon Button
        self.save_calibration_button.clicked.connect(self.handle_save_calibration_button_click)

        # When Table Data Changed Signal
        self.points_table.itemChanged.connect(self.on_table_data_changed)

        # When Spinbox Value Changed
        self.degree_spinbox.valueChanged.connect(self.on_table_data_changed)

        # When Checkbox State is Changed
        self.custom_interpolation_checkbox.stateChanged.connect(self.start_interpolation)

    ####################################
    ########### Slot Methods ###########
    ####################################

    def closeEvent(self, event):
        print("Calibration window is hidden!")
        event.accept()

    # Add Calibration Point Button
    def handle_add_cal_point_button_click(self):
        if self.last_filtered_raw_val is not None:
            row_count = self.points_table.rowCount()

            # Block Signals
            self.points_table.blockSignals(True)

            self.points_table.insertRow(row_count)

            self.points_table.setItem(row_count, 0, QTableWidgetItem(f"{self.last_filtered_raw_val:.4f}"))
            self.points_table.setItem(row_count, 1, QTableWidgetItem(f"{self.last_ref_temp:.2f}"))

            self.points_table.blockSignals(False)

            self.on_table_data_changed()
        else:
             print("Error: No data to add!")
    
    # Delete Last Row Button
    def handle_delete_last_row_button_click(self):
        row_count = self.points_table.rowCount()

        if row_count > 0:
            last_row_index = row_count - 1
            self.points_table.removeRow(last_row_index)
            self.on_table_data_changed()

        else:
            # Clean Table
            self.points_table.setRowCount(0)

            # Clean Lists
            self.x_points.clear()
            self.y_points.clear()

            # Clean Graph
            self.line_interpolation.setData([], [])

            # Clean Label
            self.coeffs_display_label.setText("Equation: Cleared")

            # Clean Graph
            self.scatter_points.setData([], [])
            self.line_interpolation.setData([], [])

            self.update_main_coeffs.emit([0.0, 0.0])

    # Clean Table Button
    def handle_clean_table_button_click(self):
        # Clean Table
        self.points_table.setRowCount(0)

        # Clean Lists
        self.x_points.clear()
        self.y_points.clear()

        # Clean Graph
        self.line_interpolation.setData([], [])

        # Clean Label
        self.coeffs_display_label.setText("Equation: Cleared")

        # Clean Graph
        self.scatter_points.setData([], [])
        self.line_interpolation.setData([], [])

        self.update_main_coeffs.emit([0.0, 0.0])

    # Save Calibration Button
    def handle_save_calibration_button_click(self):
        if not self.x_points:
                QMessageBox.warning(self, "Error", "No data to save!")
                return

        try:
            # Define and create directory structure
            base_dir = "calibration"
            table_dir = os.path.join(base_dir, "table")
            plot_dir = os.path.join(base_dir, "plot")
            os.makedirs(table_dir, exist_ok=True)
            os.makedirs(plot_dir, exist_ok=True)

            # Generate unique filename using timestamp
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

            # Prepare base measurement data
            export_data = {
                "PTAT_Signal_V": self.x_points,
                "Ref_Temp_C": self.y_points
            }
            df = pd.DataFrame(export_data)

            # Add coefficients into separate columns indexed by degree
            if hasattr(self, 'last_coeffs') and self.last_coeffs is not None:
                poly_degree = len(self.last_coeffs) - 1
                for i, coeff in enumerate(self.last_coeffs):
                    current_power = poly_degree - i
                    col_name = f"Coeff_x^{current_power}" if current_power > 0 else "Coeff_Intercept"
                    
                    # Fill only the first row with the coefficient value
                    coeff_values = [""] * len(self.x_points)
                    coeff_values[0] = coeff
                    df[col_name] = coeff_values

            # Save to Excel
            excel_path = os.path.join(table_dir, f"cal_results_{timestamp}.xlsx")
            df.to_excel(excel_path, index=False)

            # Export current plot view as PNG
            exporter = pyqtgraph.exporters.ImageExporter(self.calibration_graph_widget.getPlotItem())
            exporter.parameters()['width'] = 3000 
            image_path = os.path.join(plot_dir, f"cal_plot_{timestamp}.png")
            exporter.export(image_path)
            QMessageBox.information(self, "Success", f"Results exported to:\n{base_dir} folder!")

        except Exception as e:
            QMessageBox.critical(self, "System Error", f"Failed to export: {str(e)}!")

    # Table Changed
    def on_table_data_changed(self):
        self.x_points.clear()
        self.y_points.clear()

        for i in range(self.points_table.rowCount()):
            item_x = self.points_table.item(i, 0)
            item_y = self.points_table.item(i, 1)

            if item_x is not None and item_y is not None:
                try:
                    x_val = float(item_x.text())
                    y_val = float(item_y.text())

                    self.x_points.append(x_val)
                    self.y_points.append(y_val)

                except ValueError:
                    continue
            
            # Clean Previous Residual Plots
            if len(self.x_points) < (self.degree_spinbox.value() + 1):
                self.line_interpolation.setData([], [])
                self.scatter_points.setData(self.x_points, self.y_points)

        if len(self.x_points) >= 2:
            self.start_interpolation()
    
    def receive_live_data(self, filtered_data, ref_temp):
        if filtered_data is not None:
            self.add_cal_point_button.setEnabled(True)
            self.add_cal_point_button.setText("Add Point")
            self.last_filtered_raw_val = filtered_data
            self.last_ref_temp = ref_temp

        else:
            self.add_cal_point_button.setEnabled(False)
            self.add_cal_point_button.setText("No connection...")

    # Starts the interpolation worker based on current points and degree.
    def start_interpolation(self):
        current_degree = self.degree_spinbox.value()
        
        if len(self.x_points) <= current_degree:
            self.coeffs_display_label.setText(f"Waiting for {current_degree + 1} points...")
            return
        
        use_custom_interpolation = self.custom_interpolation_checkbox.isChecked()
        
        self.worker = CalibrationWorker(self.x_points, 
                                        self.y_points, 
                                        degree=current_degree, 
                                        use_custom=use_custom_interpolation)
        self.worker.result_ready.connect(self.on_interpolation_done)
        self.worker.start()

    def on_interpolation_done(self, equation, equation_pretty, coeffs):
        self.last_coeffs = coeffs
        self.coeffs_display_label.setText(equation_pretty)
        self.update_main_coeffs.emit(self.last_coeffs)

        if hasattr(self, 'scatter_points') and len(self.x_points) > 0:
            # Update measured points on graph
            self.scatter_points.setData(self.x_points, self.y_points)

            # Calculate and update Y-axis margins
            y_min, y_max = min(self.y_points), max(self.y_points)
            y_range = y_max - y_min
            y_padding = y_range * 0.15 if y_range > 0 else 5
            self.calibration_graph_widget.setYRange(y_min - y_padding, y_max + y_padding)

            # Generate points for the interpolation curve
            x_min, x_max = min(self.x_points), max(self.x_points)
            margin = (x_max - x_min) * 0.2 if x_max != x_min else 1.0
            x_curve = np.linspace(x_min - margin, x_max + margin, 100)
            y_curve = np.polyval(self.last_coeffs, x_curve)

            # Update interpolation curve on graph
            self.line_interpolation.setData(x_curve, y_curve)