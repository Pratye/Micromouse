# 🤖 NRC MicroMouse Competition Robot

**Updated for 2025 Competition**

A MicroPython-based micromouse robot for maze solving competitions, featuring MPU6050 gyroscope stabilization and encoder-based motor control.

## 🎯 Project Overview

This micromouse uses a Raspberry Pi Pico to navigate and solve mazes using:
- **Breadth-First Search (BFS)** pathfinding algorithm
- **Flood-fill** maze exploration strategy
- **MPU6050 gyroscope** for heading correction and straight-line movement
- **Encoder motors** for precise distance control
- **IR sensors** for wall detection

## 📁 Project Structure

```
MicroMouse-NRC-iSTEM/
├── _main.py                    # Main entry point (rename to main.py)
├── config/
│   ├── __init__.py            # Robot configuration (speeds, dimensions)
│   ├── pins.py                # Pin definitions for all hardware
│   ├── maze.py                # Maze size and goal definitions
│   └── songs.py               # Audio feedback (if buzzer used)
├── drivers/
│   ├── button.py              # Button input handler
│   ├── motor.py               # Motor control with encoder support
│   ├── mpu6050.py             # MPU6050 gyroscope driver (NEW)
│   ├── ir_sensor.py           # IR proximity sensor driver (NEW)
│   ├── ping.py                # Ultrasonic sensor driver (legacy)
│   └── buzzer.py              # Buzzer driver (removed from main)
├── maze/
│   └── __init__.py            # Maze representation and BFS pathfinding
├── robot/
│   └── __init__.py            # Robot control logic and state machine
├── PATHFINDING_ALGORITHM.md   # Detailed algorithm documentation
├── HARDWARE_SETUP.md          # Hardware wiring and calibration guide
└── README.md                  # This file
```

## 🔧 Hardware Components

### Required:
- **Raspberry Pi Pico** - MicroPython microcontroller
- **2× N20 Encoded Motors** - DC motors with quadrature encoders
- **TB6612FNG Motor Driver** - Dual H-bridge motor controller
- **MPU6050** - 6-axis gyroscope/accelerometer (I2C)
- **3× IR Proximity Sensors** - Wall detection
- **2× Push Buttons** - Mode select and start
- **2× LEDs** - Status indicators
- **Battery Pack** - Power supply

### Optional:
- **4× HC-SR04 Ultrasonic Sensors** - Alternative wall detection
- **Passive Buzzer** - Audio feedback

## 🚀 Quick Start

### ⚠️ Important: This code runs on the Raspberry Pi Pico, NOT on your computer!

If you see `ModuleNotFoundError: No module named 'machine'`, see [GETTING_STARTED.md](GETTING_STARTED.md) for setup instructions.

### 1. Setup Development Environment

See [GETTING_STARTED.md](GETTING_STARTED.md) for:
- Installing MicroPython on Pico
- Setting up Thonny IDE
- Uploading code to Pico
- Development workflow

### 2. Hardware Setup

See [HARDWARE_SETUP.md](HARDWARE_SETUP.md) for detailed wiring instructions.

**Quick Pin Reference:**
- Motors: GP2-GP12 (with encoders)
- MPU6050: GP16 (SDA), GP17 (SCL)
- IR Sensors: GP13-GP15
- Buttons: GP21-GP22
- LEDs: GP20, GP25

### 3. Verify Pin Configuration

Edit `config/pins.py` to match your wiring:
```python
MOTOR_PINS = {
    "left": {
        "forward": 8,
        "backward": 9,
        "pwm": 10,
        "encoder_a": 11,
        "encoder_b": 12
    },
    # ... etc
}
```

### 4. Calibrate Hardware

**Required Calibrations:**

1. **MPU6050**: Auto-calibrates on startup (keep robot stationary)

2. **Encoders**: Update in `robot/__init__.py`:
   ```python
   self.encoder_counts_per_cm = 10      # Adjust after testing
   self.encoder_counts_per_degree = 5   # Adjust after testing
   ```

3. **Motor Drift**: Update in `config/__init__.py`:
   ```python
   L_MOTOR_DRIFT = 0.91  # Adjust if robot veers
   R_MOTOR_DRIFT = 1.00
   ```

See [HARDWARE_SETUP.md](HARDWARE_SETUP.md) for calibration procedures.

### 5. Run the Robot

Edit `_main.py` to choose mode:
```python
# Choose one:
init_robot()            # Full maze solving
# test_motors()         # Motor testing only
# test_path_correction() # Gyroscope testing
```

## 🎮 Operation

### Robot States

1. **CRAWL Mode**: Initial maze exploration
2. **HOMING Mode**: Return to start
3. **DASH Mode**: Speed run to goal

### Button Controls

- **Start Button (GP21)**: Begin maze solving
- **Mode Button (GP22)**: Rotate orientation (during operation)

### LED Indicators

- **Status LED (GP25)**: Blinks during initialization, solid when running
- **Mode LED (GP20)**: ON in CRAWL, OFF in HOMING, blinks in DASH

## 🧠 Algorithm Details

See [PATHFINDING_ALGORITHM.md](PATHFINDING_ALGORITHM.md) for complete documentation.

**Pathfinding**: Breadth-First Search (BFS) - guarantees shortest path
**Exploration**: Greedy flood-fill with BFS fallback
**Heading Correction**: PID control with MPU6050
**Distance Control**: Encoder feedback for precision

## 📊 Key Configuration Parameters

### In `config/__init__.py`:
```python
CRAWL_PWM = 30_000    # Exploration speed
ROT_PWM = 30_000      # Rotation speed
CRAWL_VEL = 83        # Linear velocity (cm/s)
AXIL_LENGTH = 13.5    # Wheel separation (cm)
```

### In `robot/__init__.py`:
```python
kp = 50.0  # PID proportional gain for heading correction
```

## 🔬 Testing

**Test Motors:**
```python
test_motors()  # In _main.py
```

**Test Gyroscope:**
```python
test_path_correction()  # In _main.py
```

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Motors don't move | Check STBY pin (GP2) is connected |
| Robot veers | Calibrate `L_MOTOR_DRIFT` and `R_MOTOR_DRIFT` |
| Encoders not counting | Check encoder wiring and pull-ups |
| MPU6050 not responding | Verify I2C SDA/SCL connections |

See [HARDWARE_SETUP.md](HARDWARE_SETUP.md) for detailed troubleshooting.

## 📚 Documentation

- **README.md** (this file): Project overview
- **GETTING_STARTED.md**: Setup guide, fixing "machine" import error
- **HARDWARE_SETUP.md**: Complete wiring and calibration guide
- **PATHFINDING_ALGORITHM.md**: Algorithm explanation and improvements
- **requirements.txt**: MicroPython firmware information
- **requirements-dev.txt**: PC/Mac development tools

## 🏆 Competition Tips

1. **Practice**: Test extensively before competition
2. **Calibration**: Re-calibrate if behavior changes
3. **Battery**: Fully charge before each run
4. **Strategy**: CRAWL accuracy > DASH speed
5. **Backup**: Keep working version as backup

## Recent Updates (2025)

### ✅ Completed:

1. ✅ Removed buzzer and DHT sensor dependencies
2. ✅ Added MPU6050 gyroscope with PID heading control
3. ✅ Added IR sensor support (3-sensor configuration)
4. ✅ Enhanced motor driver with encoder feedback
5. ✅ Implemented real-time heading correction during movement
6. ✅ Updated pin configuration for new hardware
7. ✅ Created comprehensive documentation

### 🔄 Configuration Required:

1. Update pin assignments in `config/pins.py`
2. Calibrate encoder counts per cm/degree
3. Tune PID gains for heading control
4. Adjust motor drift compensation
5. Test and verify all sensors

---

**Good luck with your micromouse competition!** 🤖🏁# Micromouse
# Micromouse
