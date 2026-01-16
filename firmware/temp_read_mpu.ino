#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <TimerOne.h>

// ==========================================================
// >> 2nd ORDER BUTTERWORTH FILTER CLASS <<
// ==========================================================
class ButterworthFilter {
  private:
  float b0, b1, b2, a1_norm, a2_norm; // Coefficients
  float x_n_1, x_n_2, y_n_1, y_n_2; // Delay Line

  public:
  // Constructor Methods
  ButterworthFilter(float fc, float fs) {
    float T = 1.0 / fs;
    float w0 = 2.0 * PI * fc;
    float w0T = w0 * T;
    float w0T_sq = w0T * w0T;
    float sqrt2_w0T = 1.41421356 * w0T;

    // Denominator Factor
    float a0 = w0T_sq + sqrt2_w0T + 4.0;

    // Numerator coefficients
    b0 = w0T_sq / a0;
    b1 = 2.0 * w0T_sq / a0;
    b2 = w0T_sq / a0;

    // Normalized denominator coefficients
    a1_norm = (2.0 * w0T_sq - 8.0) / a0;
    a2_norm = (w0T_sq - sqrt2_w0T + 4.0) / a0;

    reset(0.0);
  }

  // Resets the filter memory to a specific value to prevent startup spikes.
  void reset(float initialValue = 0.0) {
    x_n_1 = x_n_2 = y_n_1 = y_n_2 = initialValue;
  }

  float update(float input) {

    // Update with difference equation
    float y_n = b0 * input + b1 * x_n_1 + b2 * x_n_2 - a1_norm * y_n_1 - a2_norm * y_n_2;

    // Shift memory for next iteration
    x_n_2 = x_n_1;
    x_n_1 = input;
    y_n_2 = y_n_1;
    y_n_1 = y_n;

    return y_n;
  }
};
// ==========================================================
// >> 2nd ORDER BUTTERWORTH FILTER CLASS <<
// ==========================================================


// ==========================================================
// >> HARDWARE & CONFIGURATION <<
// ==========================================================
Adafruit_MPU6050 mpu;
const int SIGNAL_PIN = A0;

const float V_REF = 5.0;
const float R_BITS = 10.0;
const float ADC_STEP = (float)(1 << int(R_BITS)) - 1;

// User Configure
const int DELAY_US = 10000; // Microseconds -> 10ms
const int FAST_DELAY_US = 1000; // Microseconds -> 1ms -> 1 kHz
const float SAMPLING_FREQ = 1000000.0 / (float)DELAY_US; // 100 Hz
const float CUT_OFF_FREQ = 0.5; // Common Cutoff Frequency
// ==========================================================
// >> HARDWARE & CONFIGURATION <<
// ==========================================================

volatile float fastRawPTAT = 0;

unsigned long previous_micros = 0;
unsigned long previous_micros_fast = 0;

// Filter objects to filter different measurements independently.
ButterworthFilter ptatFilter(CUT_OFF_FREQ, SAMPLING_FREQ); // 0.5 Hz Cutoff
ButterworthFilter tempFilter(CUT_OFF_FREQ, SAMPLING_FREQ); // 0.5 Hz Cutoff

void setup() {
  // put your setup code here, to run once:

  // Optional - ADC presclar configuration
  // ADCSRA &= ~(0x07); // Clear ADCSRA Register
  // ADCSRA |= (0x06);  // set PS_16 -> 128 to 64

  Serial.begin(1000000);

  if(!mpu.begin()) {
    Serial.println("MPU6050 is not found!");
    while(1) {
      delay(10);
    }
  }

  // Optional - I2C frequency -> 400kHz
  // Wire.setClock(400000);

  // Make Accelerometer and Gyroscope Sensors Sleep
  mpu.setAccelerometerStandby(true, true, true);
  mpu.setGyroStandby(true, true, true);
  
  Serial.println("MPU6050 is started.");

  // Initial readings to prime the filters (prevents the filter from starting at zero)
  sensors_event_t temp;
  mpu.getTemperatureSensor()->getEvent(&temp);
  float initialPTAT = (analogRead(SIGNAL_PIN) / ADC_STEP) * V_REF;

  ptatFilter.reset(initialPTAT);
  tempFilter.reset(temp.temperature);

  Timer1.initialize(FAST_DELAY_US);
  Timer1.attachInterrupt(fastSample);

  previous_micros = micros();
}

void fastSample() {
  float fastRawPTAT = (analogRead(SIGNAL_PIN) / ADC_STEP) * V_REF;

  Serial.print("F:");
  Serial.println(fastRawPTAT, 3);
}

void loop() {
  // put your main code here, to run repeatedly:
  unsigned long current_micros = micros();

  if (current_micros - previous_micros >= DELAY_US)
  {
    previous_micros += DELAY_US;

    sensors_event_t temp;
    mpu.getTemperatureSensor()->getEvent(&temp);

    // Raw Measurements
    float rawPTAT = (analogRead(SIGNAL_PIN) / ADC_STEP) * V_REF;
    float rawTemp = temp.temperature;

    // Filtered Datas
    float filteredPTAT = ptatFilter.update(rawPTAT);
    float filteredTemp = tempFilter.update(rawTemp);
    
    /*
    // 1st Degree
    float calibratedTemp = (84.4285 * filteredPTAT) - 103.8793;
    */
    // 2nd Degree
    float calibratedTemp = (-20.5336 * filteredPTAT * filteredPTAT) + (156.4829 * filteredPTAT) - 166.3680;
    /*
    // 3rd Degree
    float calibratedTemp = (39.8805 * filteredPTAT * filteredPTAT * filteredPTAT) - (230.2781 * filteredPTAT * filteredPTAT) + (521.7764 * filteredPTAT) + 377.0431;
    */

    // START: Atomic Blocking while serial printing 'S'
    noInterrupts();
    // Serial Monitor
    Serial.print("S:");
    Serial.print(rawPTAT, 3);
    Serial.print(",");
    Serial.print(filteredPTAT, 3);
    Serial.print(",");
    Serial.print(filteredTemp, 3);
    Serial.print(",");
    Serial.println(calibratedTemp, 3);
    interrupts();
    // END: Atomic Blocking while serial printing 'S'

    /*
    // SERIAL PLOTTER FOR FILTERING
    Serial.print("Unfiltered_PTAT:");
    Serial.print(PTAT_voltage, 3);      // 2. Unfiltered Signal
    Serial.print(",");
    Serial.print("Filtered_PTAT:");
    Serial.println(filtered_PTAT_voltage, 3); // 3. Filtered Signal
    */
  }
}

