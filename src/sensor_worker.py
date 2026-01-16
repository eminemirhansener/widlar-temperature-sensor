from PySide6.QtCore import QObject, Signal
import time
import serial
import serial.tools.list_ports

class SensorWorker(QObject):

    """
    Worker object for reading sensor data from serial port in a background thread.
    Emits fast_data_ready for high-speed data and slow_data_ready for processed data.
    """

    fast_data_ready = Signal(float) # Emitted for fast raw values
    slow_data_ready = Signal(list) # Emitted for slow processed values
    finished = Signal()
    error = Signal(str)

    def __init__(self, portVar, BaudRate=500000, byteSize=serial.EIGHTBITS, timeOut=2, stopbits=serial.STOPBITS_ONE):
        super().__init__()
        self._is_runnning = True # Flag to check the loop.

        self.portVar = portVar
        self.BaudRate = BaudRate
        self.byteSize = byteSize
        self.timeOut = timeOut
        self.stopbits = stopbits
        self.serial_port = None

    def run(self):

        try:
            # Initialize serial port connection
            self.serial_port = sensor_interface.initialize_port(self.portVar, 
                                                           self.BaudRate, 
                                                           self.byteSize, 
                                                           self.timeOut, 
                                                           self.stopbits) # With default settings.
            print(f"Worker: Port {self.serial_port.port} is initialized")
        
            while self._is_runnning:
                try:
                    # Read and decode incoming serial lines
                    line = sensor_interface.read_port(self.serial_port)
                    if not line:
                        continue

                    # Data decoding
                    if line.startswith("F:"):
                        value = float(line[2:])
                        self.fast_data_ready.emit(value)

                    elif line.startswith("S:"):
                        values_str = line[2:].split(",")
                        values_float = [float(v) for v in values_str]
                        self.slow_data_ready.emit(values_float)

                except (ValueError, IndexError):
                    continue

                except serial.SerialException as e:
                    self.error.emit(f"Seri Port Connection Failed: {e}")
                    self._is_runnning = False

        except Exception as e:
            self.error.emit(f"Unexpected Error!: {e}")
            self._is_runnning = False
        
        finally:
            if self.serial_port and self.serial_port.is_open:
                self.serial_port.close()
                print("Worker: Serial port is closed.")

            self.finished.emit()

    def stop(self):
        self._is_runnning = False


class sensor_interface:

    """
    Interface for serial port operations, including port discovery and reading.
    """

    @staticmethod
    def findPorts():

        ports = serial.tools.list_ports.comports()
        
        portList = []
        for port in ports:
            portList.append(str(port))
        
        return portList
    
    # Initialize Serial Port
    @staticmethod
    def initialize_port(portVar, BaudRate=1000000, byteSize=serial.EIGHTBITS, timeOut=2, stopBits=serial.STOPBITS_ONE):
        serialPort = serial.Serial(
                                   port=portVar,
                                   baudrate=BaudRate,
                                   bytesize=byteSize,
                                   timeout=timeOut,
                                   stopbits=stopBits
                                   )

        print(f"Serial connection is initialized on {serialPort.port} at {serialPort.baudrate} baudrate.")
        
        return serialPort
    
    # Read transmitting data
    @staticmethod
    def read_port(serialPort):  
        try:
            # Data reading
            packet = serialPort.readline()

            if packet:
                return packet.decode('utf-8', errors='ignore').rstrip('\r\n')
            else:
                time.sleep(0.001)

        except Exception as e:
            print("read_port: SERIAL ERROR!")
