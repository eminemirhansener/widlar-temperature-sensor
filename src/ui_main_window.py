import sys
from PySide6.QtWidgets import QWidget, QPushButton, QLabel, QComboBox, QVBoxLayout, QHBoxLayout, QCheckBox
import pyqtgraph as pg

class UI_MainWindow(object):

    """
    UI setup class for the main window, defining widgets and layouts.
    """
    
    def setupUI(self, MainWindow):
        super().__init__()

        ###############################################
        ################# Main Window #################
        ###############################################
        MainWindow.setObjectName("Main Window")
        MainWindow.setWindowTitle("Widlar Temperature Sensing")
        MainWindow.resize(600, 400)
        ###############################################
        ################# Main Window #################
        ###############################################


        ###############################################
        ################### Widgets ###################
        ###############################################
        
        # Start Button
        self.start_button = QPushButton("Read Data")
        self.start_button.setObjectName("sensorReadButton")

        # Reload Button
        self.reload_button = QPushButton("Reload COM Ports")
        self.reload_button.setObjectName("reloadCOMPortsButton")

        # Calibration Menu Button
        self.calibration_menu_button = QPushButton("Calibration Menu")
        self.calibration_menu_button.setObjectName("calibrationMenuButton")

        # Spectrum Menu Button
        self.spectrum_button = QPushButton("Spectrum Analysis")
        self.spectrum_button.setObjectName("spectrumButton")

        # Data Display Label
        self.data_display_label = QLabel("Waiting for data...")
        self.data_display_label.setObjectName("dataDisplayLabel")

        # Port Combobox
        self.port_select_combobox = QComboBox()
        self.port_select_combobox.setObjectName("portSelectCombobox")

        # Temperature Select Checkbox
        self.temp_select_checkbox = QCheckBox("Use Simultaneous Calibration")
        self.temp_select_checkbox.setChecked(True)

        # Raw Data Graph
        self.raw_data_graph_widget = pg.PlotWidget()
        self.raw_data_graph_widget.setBackground('w')
        raw_data_plot_item = self.raw_data_graph_widget.getPlotItem()
        raw_data_plot_item.setTitle("Raw Sensor Data", color="b", size="15pt")
        self.raw_graph_legend = self.raw_data_graph_widget.addLegend()
        self.line_unfiltered = raw_data_plot_item.plot(pen=pg.mkPen('r', width=1), name="Unfiltered PTAT")
        self.line_filtered = raw_data_plot_item.plot(pen=pg.mkPen('g', width=1), name="Filtered PTAT")
        raw_data_plot_item.setLabel('left', 'PTAT Signal', 'V')
        raw_data_plot_item.setLabel('bottom', 'Sample Number')
        raw_data_plot_item.showGrid(x=True, y=True)

        # Processed Data Graph
        self.processed_data_graph_widget = pg.PlotWidget()
        self.processed_data_graph_widget.setBackground('w')
        processed_data_plot_item = self.processed_data_graph_widget.getPlotItem()
        processed_data_plot_item.setTitle("Reference/Calibrated Temperature", color="b", size="15pt")
        self.processed_graph_legend = self.processed_data_graph_widget.addLegend()
        self.line_ref_temp = processed_data_plot_item.plot(pen=pg.mkPen('b', width=1), name="Reference Temperature")
        self.line_cal_temp = processed_data_plot_item.plot(pen=pg.mkPen('m', width=1), name="Calibrated Temperature")
        processed_data_plot_item.setLabel('left', 'Temperature', '°C')
        processed_data_plot_item.setLabel('bottom', 'Sample Number')
        processed_data_plot_item.showGrid(x=True, y=True)

        # Set Layout
        self.centralWidget = QWidget(MainWindow)
        self.vbox_layout = QVBoxLayout(self.centralWidget)
        self.hbox_layout_1 = QVBoxLayout()
        self.hbox_layout_2 = QHBoxLayout()

        # Add Widgets
        self.hbox_layout_1.addWidget(self.raw_data_graph_widget)
        self.hbox_layout_1.addWidget(self.processed_data_graph_widget)

        self.hbox_layout_2.addWidget(self.reload_button)
        self.hbox_layout_2.addWidget(self.port_select_combobox)
        self.hbox_layout_2.addWidget(self.data_display_label)
        self.hbox_layout_2.addWidget(self.spectrum_button)

        self.vbox_layout.addWidget(self.temp_select_checkbox)

        self.vbox_layout.addLayout(self.hbox_layout_1)
        self.vbox_layout.addLayout(self.hbox_layout_2)

        self.vbox_layout.addWidget(self.start_button)
        
        self.vbox_layout.addWidget(self.calibration_menu_button)

        MainWindow.setCentralWidget(self.centralWidget)

        ###############################################
        ################### Widgets ###################
        ###############################################

