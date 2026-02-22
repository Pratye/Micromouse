# MicroMouse Hardware Setup Guide

## Hardware Components

### 1. Raspberry Pi Pico
- Microcontroller running MicroPython
- 40 GPIO pins
- Dual-core ARM Cortex-M0+

### 2. Motor System
- **Motors**: 2× N20 DC motors with encoders
- **Motor Driver**: TB6612FNG dual H-bridge
- **Power**: Separate motor power supply recommended

### 3. Sensors
- **Gyroscope**: MPU6050 (I2C)
- **Wall Detection**: 3× IR proximity sensors
- **Alternative**: 4× HC-SR04 ultrasonic sensors (legacy)

### 4. User Interface
- **Buttons**: 2× push buttons (mode select, start)
- **LEDs**: 2× indicator LEDs (status, mode)

---

## Pin Configuration

### Verify Your Pin Connections

The pin configuration is defined in `config/pins.py`. **Verify and adjust these to match your actual wiring:**

#### Buttons
```python
BUTTON_PINS = {
    "mode_select": 22,  # GP22 - Mode selection button
    "start": 21         # GP21 - Start/Stop button
}
```

#### LEDs
```python
LED_PINS = {
    "status": 25,       # GP25 - Built-in LED or external
    "mode": 20          # GP20 - Mode indicator LED
}
```

#### TB6612FNG Motor Driver
```python
MOTOR_PINS = {
    "left": {
        "forward": 8,    # GP8  - AIN1 (left motor direction)
        "backward": 9,   # GP9  - AIN2 (left motor direction)
        "pwm": 10,       # GP10 - PWMA (left motor speed)
        "encoder_a": 11, # GP11 - Left encoder channel A
        "encoder_b": 12  # GP12 - Left encoder channel B
    },
    "right": {
        "forward": 6,    # GP6  - BIN1 (right motor direction)
        "backward": 7,   # GP7  - BIN2 (right motor direction)
        "pwm": 5,        # GP5  - PWMB (right motor speed)
        "encoder_a": 4,  # GP4  - Right encoder channel A
        "encoder_b": 3   # GP3  - Right encoder channel B
    }
}

MOTOR_STANDBY_PIN = 2  # GP2 - STBY (set HIGH to enable motors)
```

**TB6612FNG Wiring Notes:**
- Connect VM to motor power supply (6-12V)
- Connect VCC to 3.3V
- Connect GND to common ground
- PWMA/PWMB pins need PWM-capable GPIO
- STBY must be HIGH to enable motors

#### IR Sensors
```python
IR_SENSOR_PINS = {
    "front": 13,        # GP13 - Front wall sensor
    "left": 14,         # GP14 - Left wall sensor
    "right": 15         # GP15 - Right wall sensor
}
```

**IR Sensor Notes:**
- Most IR proximity sensors output HIGH when obstacle detected
- If your sensors are active-low, modify `drivers/ir_sensor.py:23`
- Adjust sensor positioning for optimal wall detection (typically 45° angles)

#### MPU6050 Gyroscope (I2C)
```python
MPU6050_PINS = {
    "sda": 16,          # GP16 - I2C SDA
    "scl": 17,          # GP17 - I2C SCL
    "address": 0x68     # Default I2C address
}
```

**MPU6050 Wiring:**
- VCC → 3.3V
- GND → GND
- SDA → GP16 (or your chosen SDA pin)
- SCL → GP17 (or your chosen SCL pin)
- AD0 → GND (for 0x68 address)

**Note**: If AD0 is connected to VCC, the address becomes 0x69

---

## Wiring Diagram

```
Raspberry Pi Pico                    TB6612FNG Motor Driver
┌─────────────────────┐              ┌──────────────────┐
│                     │              │                  │
│  GP2  ──────────────┼──────────────┤ STBY             │
│  GP5  ──────────────┼──────────────┤ PWMB  ──→ Motor B│
│  GP6  ──────────────┼──────────────┤ BIN1             │
│  GP7  ──────────────┼──────────────┤ BIN2             │
│  GP8  ──────────────┼──────────────┤ AIN1             │
│  GP9  ──────────────┼──────────────┤ AIN2             │
│  GP10 ──────────────┼──────────────┤ PWMA  ──→ Motor A│
│                     │              │                  │
│  3.3V ──────────────┼──────────────┤ VCC              │
│  GND  ──────────────┼──────────────┤ GND              │
│                     │              │                  │
│                     │              │ VM ←── Motor Pwr │
└─────────────────────┘              └──────────────────┘

                                     MPU6050
                                     ┌──────────┐
                                     │          │
        ┌────────────────────────────┤ VCC      │
        │                            │ GND      │
        │    ┌───────────────────────┤ SCL      │
        │    │   ┌───────────────────┤ SDA      │
        │    │   │                   └──────────┘
        ↓    ↓   ↓
     3.3V  GND GP17 GP16
```

---

## Motor Encoder Calibration

The encoder values need to be calibrated for your specific motors.

### Step 1: Determine Encoder Counts per CM

1. Place robot on a smooth surface with measurement markings
2. Run calibration code:

```python
from drivers.motor import TwoWheel
from config.pins import MOTOR_PINS, MOTOR_STANDBY_PIN
from config import AXIL_LENGTH, CRAWL_PWM
from utime import sleep_ms

motors = TwoWheel(MOTOR_PINS, AXIL_LENGTH, MOTOR_STANDBY_PIN)
motors.reset_encoders()

# Move forward for 2 seconds at CRAWL_PWM
motors.straight(CRAWL_PWM)
sleep_ms(2000)
motors.stop()

# Read encoder counts
left, right = motors.get_encoder_counts()
avg_counts = (abs(left) + abs(right)) / 2

# Manually measure distance traveled
print(f"Average counts: {avg_counts}")
print("Measure actual distance traveled in cm")
# If robot moved 20 cm: counts_per_cm = avg_counts / 20
```

3. Update `robot/__init__.py:51`:
```python
self.encoder_counts_per_cm = YOUR_CALIBRATED_VALUE
```

### Step 2: Determine Encoder Counts per Degree

1. Run rotation calibration:

```python
motors.reset_encoders()

# Rotate 360 degrees (4 × 90° turns)
for i in range(4):
    motors.rot(-ROT_PWM, 0)
    sleep_ms(ROT_TIME)
    motors.stop()
    sleep_ms(500)

# Read encoder counts
left, right = motors.get_encoder_counts()
avg_counts = (abs(left) + abs(right)) / 2

# Calculate counts per degree
counts_per_degree = avg_counts / 360
print(f"Counts per degree: {counts_per_degree}")
```

2. Update `robot/__init__.py:52`:
```python
self.encoder_counts_per_degree = YOUR_CALIBRATED_VALUE
```

---

## MPU6050 Calibration

The gyroscope must be calibrated when stationary.

### Automatic Calibration

The robot automatically calibrates the MPU6050 on startup:
```python
# In _main.py, this happens automatically
mpu.calibrate(100)  # Takes 100 samples at rest
```

### Manual Calibration Test

```python
from drivers.mpu6050 import MPU6050

mpu = MPU6050(sda_pin=16, scl_pin=17)
print("Keep robot stationary...")
mpu.calibrate(200)

# Test heading tracking
mpu.reset_heading()
for i in range(10):
    mpu.update_heading(0.1)  # 0.1 second updates
    print(f"Heading: {mpu.get_heading():.1f}°")
    sleep_ms(100)
```

---

## Motor Drift Compensation

If your robot doesn't move straight, adjust motor drift values:

### Test Procedure:

1. Place robot on floor with measuring tape
2. Mark starting position and orientation
3. Drive forward 1 meter
4. Measure lateral deviation

### Adjustment:

If robot drifts **left** → decrease `L_MOTOR_DRIFT`
If robot drifts **right** → decrease `R_MOTOR_DRIFT`

Edit `config/__init__.py`:
```python
# Example: robot drifts slightly left, so reduce left motor power
L_MOTOR_DRIFT = 0.91  # Reduce from 1.0 to compensate
R_MOTOR_DRIFT = 1.00
```

**Important**: Keep at least one value at 1.0

---

## IR Sensor Adjustment

### Sensor Positioning

For optimal wall detection:
- **Front sensor**: Mounted at front center, facing forward
- **Left sensor**: Mounted at ~45° angle on left side
- **Right sensor**: Mounted at ~45° angle on right side

### Sensor Threshold

If using analog IR sensors, you may need to adjust thresholds:
```python
# In drivers/ir_sensor.py, modify detection logic
def is_wall_detected(self):
    analog_value = self.sensor.read_u16()  # For analog sensors
    threshold = 30000  # Adjust based on testing
    return analog_value > threshold
```

### Testing IR Sensors

```python
from drivers.ir_sensor import IRSensorArray
from config.pins import IR_SENSOR_PINS

sensors = IRSensorArray(IR_SENSOR_PINS)

# Continuous reading test
while True:
    walls = sensors.read_all()
    print(f"Front: {walls['front']}, Left: {walls['left']}, Right: {walls['right']}")
    sleep_ms(200)
```

---

## PID Tuning for Heading Correction

The gyroscope uses PID control for maintaining straight-line movement.

### Current Settings:
```python
# In robot/__init__.py:228
kp = 50.0   # Proportional gain
ki = 0.0    # Integral gain (currently disabled)
kd = 0.1    # Derivative gain
```

### Tuning Guide:

1. **Start with Kp only**:
   - Increase Kp if robot doesn't correct enough
   - Decrease Kp if robot oscillates

2. **Add Kd for stability**:
   - Increase Kd to reduce oscillations
   - Too much Kd causes sluggish response

3. **Add Ki for steady-state error** (optional):
   - Only if robot has consistent drift
   - Start with very small values (0.01)

### Testing:

```python
# Test straight-line movement
robot._mpu.reset_heading()
robot._move(direction=Direction.UP)
# Observe: Does it stay straight? Does it oscillate?
```

---

## Power Considerations

### Recommended Power Setup:

1. **Raspberry Pi Pico**:
   - USB power (5V) or LiPo with voltage regulator (3.3V)
   - Current: ~100-200mA

2. **Motors**:
   - Separate battery pack (6-12V)
   - Current: ~500-1000mA per motor (peak)

3. **Common Ground**:
   - **Critical**: Connect Pico GND and motor power GND together

### Battery Options:

- **2S LiPo (7.4V)**: Good for N20 motors, compact
- **6× AA batteries (9V)**: Easy to replace, heavier
- **3S LiPo (11.1V)**: Maximum performance, requires voltage regulation for Pico

---

## Troubleshooting

### Motors don't move:
- Check STBY pin is HIGH
- Verify motor power supply voltage
- Test with simple motor test code
- Check TB6612FNG wiring

### Robot doesn't drive straight:
- Calibrate motor drift values
- Check wheel alignment
- Verify encoder connections
- Calibrate MPU6050

### Encoders not counting:
- Check pull-up resistors (internal pull-ups enabled in code)
- Verify encoder A/B connections
- Test with oscilloscope if available
- Check encoder power (typically 3.3V)

### MPU6050 not responding:
- Verify I2C connections (SDA/SCL)
- Check I2C address (0x68 or 0x69)
- Test with I2C scanner code
- Ensure VCC is 3.3V (not 5V)

### IR sensors always triggered or never triggered:
- Check sensor orientation
- Adjust detection threshold
- Test with multimeter or serial output
- Verify active-high vs active-low logic

---

## Next Steps

1. ✅ Verify all pin connections match `config/pins.py`
2. ✅ Test each component individually:
   - Buttons
   - LEDs
   - Motors (without encoders)
   - Encoders
   - IR sensors
   - MPU6050
3. ✅ Calibrate encoders
4. ✅ Calibrate MPU6050
5. ✅ Tune motor drift
6. ✅ Tune PID gains
7. ✅ Run full maze solving test

Good luck with your micromouse! 🤖
