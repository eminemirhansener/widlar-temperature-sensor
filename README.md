# BJT Widlar-Based Temperature Measurement and Analysis System

This project is a comprehensive temperature measurement system that combines an analog temperature sensor based on a **BJT Widlar current mirror** with advanced digital signal processing and real-time data visualization.

## 📁 Project Files

* **Arduino Code:** `temp_read_mpu.ino`
* **Python GUI Application:**
    * `main_controller.py` – Main window controller
    * `ui_main_window.py` – Main interface design
    * `calibration_controller.py` – Calibration window controller
    * `calibration_window.py` – Calibration interface
    * `calibration_worker.py` – Calibration background processor
    * `spectrum_controller.py` – Spectrum analysis window controller
    * `spectrum_window.py` – Spectrum interface
    * `FFT_worker.py` – FFT background processor
    * `sensor_worker.py` – Serial port data reading handler
    * `signal_processor.py` – Signal processing helper class

## 🛠️ Hardware Requirements

* **Arduino** (Uno/Nano, etc.)
* **MPU6050** (Reference temperature sensor)
* **BJT Widlar Current Mirror Circuit** (Built with discrete components)
* **5V Power Supply**



## 💻 Software Requirements

* Python 3.8+
* PySide6
* PyQtGraph
* NumPy
* pandas
* pyserial
* Arduino IDE

## ⚙️ Installation

### 1. Uploading the Arduino Code
1. Open the `temp_read_mpu.ino` file in the **Arduino IDE**.
2. Install the required libraries:
   * Adafruit MPU6050
   * Adafruit Sensor
   * TimerOne
3. Upload the code to your Arduino board.

### 2. Preparing the Python Environment
```bash
pip install PySide6 pyqtgraph numpy pandas pyserial
```

### 3. Running the GUI Application
```bash
python main_controller.py
```

## 🖥️ GUI Interface

### 1. Main Window
The main window displays real-time raw and filtered **PTAT (Proportional to Absolute Temperature)** signals, along with reference and calibrated temperature values.

![Main Window](screenshots/main_window.png)

**Features:**
* Serial port selection and connection management.
* Real-time data plotting.
* Access to calibration and spectrum analysis windows.
* Dynamic application of calibration coefficients.

### 2. Calibration Window
Allows the user to create a polynomial-based calibration curve by entering reference temperature points.

![Calibration Window](screenshots/calibration_window.png)

**Features:**
* Manual data point addition/deletion.
* 1st, 2nd, and 3rd-degree polynomial interpolation.
* Real-time curve fitting visualization.
* Save calibration results as Excel and PNG files.

### 3. Spectrum Analysis Window
Analyzes the frequency spectrum of the PTAT signal in real-time.

![Spectrum Analysis](screenshots/spectrum_window.png)

**Features:**
* Choice between Custom or NumPy-based FFT.
* Hanning window and detrend processing.
* Peak frequency display.
* Spectrum analysis with 1024-sample data packets.

---

## 📊 System Specifications

* **Analog Core:** PTAT voltage generation via BJT Widlar current mirror.
* **Analog Processing:** Differential amplifier with a gain of 100 and offset removal.
* **Digital Filtering:** 2nd-order Butterworth filter (0.5 Hz cutoff frequency).
* **Sampling:** Multi-rate architecture with 1 kHz (fast) and 100 Hz (slow) sampling.
* **Calibration:** Linearization via polynomial regression.
* **Data Visualization:** Real-time graphs and spectral analysis.

---

## 🔧 Project Structure

```text
📦 Widlar_Temperature_Sensor
├── 📂 docs/                      # Project report and documentation
│   └── 📜 Project_Report.pdf     # Full technical report (English)
├── 📂 firmware/                  # Arduino-side source code
│   └── 📜 temp_read_mpu.ino      # Arduino main code
├── 📂 src/                       # Python-side source code (GUI & Logic)
│   ├── 📜 main_controller.py      # Main window controller
│   ├── 📜 ui_main_window.py       # Main interface class
│   ├── 📜 calibration_controller.py
│   ├── 📜 calibration_window.py
│   ├── 📜 calibration_worker.py
│   ├── 📜 spectrum_controller.py
│   ├── 📜 spectrum_window.py
│   ├── 📜 FFT_worker.py
│   ├── 📜 sensor_worker.py
│   └── 📜 signal_processor.py
├── 📂 screenshots/               # GUI screenshots for documentation
└── 📜 README.md                  # Project documentation
```

## 📈 Performance

* **Resolution:** $\approx 0.25$°C/bit (10-bit ADC)
* **Error Margin:** $\pm 0.28$°C RMSE (post-calibration)
* **Sampling Rate:** 1 kHz (raw data), 100 Hz (processed data)
* **Operating Range:** 25°C - 70°C (calibrated)

---

## 🚀 Future Enhancements

* **Bandgap Reference:** Integration of a Bandgap reference circuit for higher stability.
* **Hardware Filtering:** Addition of an active anti-aliasing filter to the analog stage.
* **Advanced Algorithms:** Implementation of adaptive filtering algorithms such as the Kalman Filter.
* **Expandability:** Support for multiple sensor nodes.

---

## 📚 Technical Documentation & Report

For a deeper dive into the theoretical background, circuit analysis, and detailed experimental results, please refer to the full project report. 

You can access the document via the link below:
* [**Detailed Project Report (PDF)**](docs/Project_Report.pdf)

The report covers:
* Mathematical derivation of the Widlar Current Mirror PTAT voltage.
* Analysis of the differential amplifier and offset stages.
* Detailed explanation of the 2nd-order Butterworth filter implementation.
* Discussion on the polynomial regression results and error margins.

## 📄 License

This project was developed for academic purposes. The source code and design files are open-access and can be freely used or modified.