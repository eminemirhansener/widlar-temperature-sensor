from PySide6.QtCore import QThread, Signal
import numpy as np
from signal_processor import SignalProcessor

class CalibrationWorker(QThread):

    """
    Worker thread for performing polynomial interpolation in the background to avoid blocking the UI.
    Emits result_ready signal with equation strings and coefficients.
    """

    # Signal emitted when interpolation is complete: (equation, pretty_equation, coeffs)
    result_ready = Signal(str, str, list)

    def __init__(self, x_points, y_points, degree=1, use_custom=False):
        super().__init__()
        self.x = x_points
        self.y = y_points
        self.degree = degree
        self.use_custom = use_custom

    def run(self):
        try:
            if len(self.x) > self.degree:

                if self.use_custom == True:
                    # Least Squares Method with custom perform_interpolation()
                    coeffs = SignalProcessor.perform_interpolation(self.x, self.y, self.degree)
                
                if self.use_custom == False:
                    # Least Squares Method with Numpy
                    coeffs = np.polyfit(self.x, self.y, self.degree)
                
                # Build the equation string in a readable format (e.g., "y = a x^2 + b x + c")
                equation_parts = []

                for i, c in enumerate(coeffs):
                    power = (len(coeffs) - 1) -i
                    if power > 0:
                        equation_parts.append(f"{c:.4f}x^{power}")
                    else:
                        equation_parts.append(f"{c:.4f}")

                equation_pretty = "<i>y</i> = "
                
                for i, c in enumerate(coeffs):
                    power = (len(coeffs) - 1) - i
                    
                    prefix = ""
                    if i > 0:
                        prefix = " + " if c >= 0 else " - "
                    elif c < 0:
                        prefix = "-"
                    
                    val = abs(c)
                    
                    term = f"{val:.4f}"
                    if power > 0:
                        term += "<i>x</i>"
                        if power > 1:
                            term += f"<sup>{power}</sup>"
                    
                    equation_pretty += prefix + term

                equation = "y = " + " + ".join(equation_parts).replace("+ -", "- ")
                self.result_ready.emit(equation, equation_pretty, list(coeffs))
                
        except Exception as e:
            print(f"Interpolation Error: {e}")
