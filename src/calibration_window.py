from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QSpinBox, QHeaderView, QLabel, QCheckBox
from PySide6.QtCore import Qt
import pyqtgraph as pg
    
class CalibrationWindow(QDialog):

    """
    Dialog window for data calibration, including point table, graph, and controls.
    """

    def __init__(self, parent=None):
        
        ###############################################
        ################# Calibration Window ##########
        ###############################################
        super().__init__(parent)
        self.setWindowTitle("Data Calibration & Recording")
        self.resize(600, 400)
        ###############################################
        ################# Calibration Window ##########
        ###############################################

        ###############################################
        ################# Widgets #####################
        ###############################################
        # CLose Button
        self.close_button = QPushButton("Close")
        self.close_button.setObjectName("closeButton")

        # Calibration Points Table
        self.points_table = QTableWidget(0, 2)
        self.points_table.setHorizontalHeaderLabels(["Filtered PTAT [V]", "Reference Temperature [°C]"])
        self.points_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        # Add Calibration Point Button
        self.add_cal_point_button = QPushButton("Add Point")
        self.add_cal_point_button.setObjectName("addCalPointButton")

        # Clean Table Button
        self.clean_table_button = QPushButton("Clean Table")
        self.clean_table_button.setObjectName("cleanTableButton")

        # Delete Last Row Button
        self.delete_last_row_button = QPushButton("Delete")
        self.delete_last_row_button.setObjectName("deleteLastRowButton")

        # Save Calibration Button
        self.save_calibration_button = QPushButton("Save Calibration")
        self.save_calibration_button.setObjectName("saveCalibrationButton")

        # Coefficients Label
        self.coeffs_display_label = QLabel("Interpolated Line Coefficients")
        self.coeffs_display_label.setObjectName("coeffsDisplayLabel")
        self.coeffs_display_label.setTextFormat(Qt.TextFormat.RichText)

        # Degree Spinbox
        self.degree_label = QLabel("Polynom Degree:")
        self.degree_spinbox = QSpinBox()
        self.degree_spinbox.setRange(1, 3)
        self.degree_spinbox.setValue(1)

        # Custom Interpolation Checkbox
        self.custom_interpolation_checkbox = QCheckBox("Use Custom Interpolation Method")
        self.custom_interpolation_checkbox.setChecked(False)

        # Raw Data Graph
        self.calibration_graph_widget = pg.PlotWidget(
            axisItems={'bottom': FixedDecimalAxis(orientation='bottom'),
                    'left':   FixedDecimalAxis(orientation='left')}
        )
        
        self.calibration_graph_widget.setBackground('w')
        calibration_plot_item = self.calibration_graph_widget.getPlotItem()
        calibration_plot_item.setTitle("Calibration Curve", color="b", size="15pt")
        self.raw_graph_legend = self.calibration_graph_widget.addLegend()
        self.line_interpolation = calibration_plot_item.plot(pen=pg.mkPen('r', width=1), name="Interpolation Curve")
        self.scatter_points = calibration_plot_item.plot(
                                                            pen=None, 
                                                            symbol='o', 
                                                            symbolSize=10, 
                                                            symbolBrush=('b'), 
                                                            name="Measured Points"
                                                        )
        calibration_plot_item.setLabel('left', 'Temperature Value', '°C')
        calibration_plot_item.setLabel('bottom', 'PTAT Signal', 'V')
        calibration_plot_item.showGrid(x=True, y=True)

        # set layout
        self.central_layout = QVBoxLayout(self)
        self.layout_1 = QVBoxLayout()
        self.layout_2 = QHBoxLayout()
        self.layout_3 = QHBoxLayout()
        self.layout_4 = QHBoxLayout()

        self.layout_1.addWidget(self.custom_interpolation_checkbox)
        self.layout_1.addWidget(self.points_table)

        self.layout_2.addWidget(self.add_cal_point_button)
        self.layout_2.addWidget(self.clean_table_button)

        self.layout_3.addWidget(self.coeffs_display_label)
        self.layout_3.addWidget(self.degree_spinbox)

        self.layout_4.addWidget(self.delete_last_row_button)
        self.layout_4.addWidget(self.save_calibration_button)

        self.central_layout.addWidget(self.close_button)
        self.central_layout.addWidget(self.calibration_graph_widget)
        
        self.layout_1.addLayout(self.layout_2)
        self.layout_1.addLayout(self.layout_4)
        self.central_layout.addLayout(self.layout_3)
        self.central_layout.addLayout(self.layout_1)
        ###############################################
        ################# Widgets #####################
        ###############################################


class FixedDecimalAxis(pg.AxisItem):
    """
    Custom axis item to format tick labels to 3 decimal places for precision in graphs.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def tickStrings(self, values, scale, spacing):
        # Format every tick to 3-decimal values
        return [f"{v:.3f}" for v in values]