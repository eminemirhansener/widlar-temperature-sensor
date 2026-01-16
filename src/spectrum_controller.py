from PySide6.QtWidgets import QDialog
from PySide6.QtCore import Signal, QThread, Slot
import numpy as np
from spectrum_window import UI_Spectrum_Window
from signal_processor import SignalProcessor
from FFT_worker import FFTWorker

class SpectrumController(UI_Spectrum_Window):

    """
    Controller for the spectrum analysis window, handling data buffering and FFT triggering.
    """

    def __init__(self, parent=None, fs=1000):
        super().__init__()

        self.fs = fs
        self.buffer_size = 1024
        self.data_buffer = []
        self.is_active = False

    # is active if the window is active.
    def showEvent(self, event):
        self.is_active = True
        self.data_buffer.clear()
        super().showEvent(event)
    
    # is not active if the window is not active.
    def hideEvent(self, event):
        self.is_active = False
        super().hideEvent(event)

    @Slot(float)
    def handle_fast_data(self, value):
        # Handle fast data if only the window is open.
        if not self.is_active:
            return
        
        self.data_buffer.append(value)

        # Start FFT calculation when the buffer is full.
        if len(self.data_buffer) >= self.buffer_size:
            current_batch = list(self.data_buffer)
            self.data_buffer.clear()
            self.start_fft_calculation(current_batch)

    def start_fft_calculation(self, data):
        # Starts a new FFT worker thread with the buffered data.
        use_custom = self.custom_FFT_checkbox.isChecked()
        self.worker = FFTWorker(data, self.fs, use_custom=use_custom)
        self.worker.fft_finished.connect(self.update_spectrum_plot)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.start()

    def update_spectrum_plot(self, freqs, mags):
        self.spectrum_graph_line.setData(freqs, mags)

        # Display peak frequency
        if len(mags) > 0:
            peak_idx = np.argmax(mags)
            self.peak_freq_label.setText(f"Peak Frequency: {freqs[peak_idx]:.2f} Hz")

