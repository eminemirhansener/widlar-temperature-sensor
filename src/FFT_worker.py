from PySide6.QtCore import QThread, Signal
import numpy as np
from signal_processor import SignalProcessor

class FFTWorker(QThread):

    """
    Worker thread for computing FFT in the background.
    Supports custom or NumPy-based FFT, emits frequency and magnitude arrays.
    """

    # Signal emitted with frequencies and dB magnitudes
    fft_finished = Signal(np.ndarray, np.ndarray)

    def __init__(self, data, fs, use_custom=False):
        super().__init__()
        self.data = data
        self.fs = fs
        self.use_custom = use_custom

    def run(self):
        try:

            n = len(self.data)

            if n < 2:
                return
            
            # Pre-processing: Detrend the signal by subtracting mean to remove DC offset
            y = np.array(self.data)
            y_detrended = y - np.mean(y)

            # Hanning Window
            window = np.hanning(len(y_detrended))
            y_processed = y_detrended * window

            window_sum = np.sum(window)

            half_n = n // 2

            if self.use_custom:
                # OPTION A: CUSTOM RECURSIVE FFT
                fft_output = SignalProcessor.FFT(y_processed)
                
                # Normalize and extract positive half plane
                raw_magnitudes = np.abs(fft_output)[:half_n] * 2.0 / window_sum
                
                # Generate frequency axis manually
                frequencies = np.linspace(0, self.fs / 2, half_n)
            
            else:
                # OPTION B: NUMPY RFFT (Optimized Library Function)
                fft_output = np.fft.rfft(y_processed)
                
                # Normalize (Numpy's RFFT requires *2/n to match physical amplitude)
                raw_magnitudes = np.abs(fft_output) * 2.0 / window_sum
                
                # Generate frequency axis automatically
                frequencies = np.fft.rfftfreq(n, d=1/self.fs)
                
                # Trim to match half_n for consistency with custom (exclude Nyquist if needed)
                if len(frequencies) > half_n:
                    frequencies = frequencies[:half_n]
                    raw_magnitudes = raw_magnitudes[:half_n]

            # 2. Convert to Decibels (Logarithmic Scale)
            # Adding 1e-6 prevents log10(0) error
            magnitudes_db = 20 * np.log10(raw_magnitudes + 1e-6)

            self.fft_finished.emit(frequencies, magnitudes_db)

        except Exception as e:
            print(f"FFT Calculation Error: {e}")
