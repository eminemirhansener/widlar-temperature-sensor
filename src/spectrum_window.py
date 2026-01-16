from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox
import pyqtgraph as pg

class UI_Spectrum_Window(QDialog):

    """
    Dialog window for real-time FFT spectrum analysis, including graph and controls.
    """
    
    def __init__(self, parent=None):
        
        ###############################################
        ################# Calibration Window ##########
        ###############################################
        super().__init__(parent)
        self.setWindowTitle("Real Time FFT Spectrum Analysis")
        self.resize(600, 400)
        ###############################################
        ################# Calibration Window ##########
        ###############################################

        ###############################################
        ################# Widgets #####################
        ###############################################

        # Spectrum Graph
        self.spectrum_graph_widget = pg.PlotWidget()
        self.spectrum_graph_widget.setBackground('k')
        self.spectrum_graph_item = self.spectrum_graph_widget.getPlotItem()
        self.spectrum_graph_item.showGrid(x=True, y=True)
        self.spectrum_graph_item.setLabel('left', 'Magnitude')
        self.spectrum_graph_item.setLabel('bottom', 'Frequency', 'Hz')
        self.spectrum_graph_line = self.spectrum_graph_item.plot(pen=pg.mkPen('y', width=1.5))

        # Info Labels
        self.fs_label = QLabel("Sampling Rate: 1000Hz")
        self.fs_label.setObjectName("fsLabel")
        
        self.peak_freq_label = QLabel("Peak Frequency: - Hz")
        self.peak_freq_label.setObjectName("peakFreqLabel")

        # Custom Interpolation Checkbox
        self.custom_FFT_checkbox = QCheckBox("Use Custom FFT Method")
        self.custom_FFT_checkbox.setChecked(False)

        # Layouts
        self.main_layout = QVBoxLayout(self)
        self.info_layout = QHBoxLayout()

        self.info_layout.addWidget(self.fs_label)
        self.info_layout.addWidget(self.peak_freq_label)
        self.info_layout.addWidget(self.custom_FFT_checkbox)

        self.main_layout.addLayout(self.info_layout)
        self.main_layout.addWidget(self.spectrum_graph_widget)

        ###############################################
        ################# Widgets #####################
        ###############################################