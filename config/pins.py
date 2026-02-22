"""
This is the file for GPIO pin configuration.
Hardware: Raspberry Pi Pico with MicroPython
- 2x N20 Encoded Motors via TB6612FNG motor driver
- 2x LEDs for signaling
- 2x Push buttons for mode selection
- 3x IR sensors for wall detection
- 1x MPU6050 gyroscope/accelerometer
"""

# Button Configuration (2 buttons for mode selection)
BUTTON_PINS = {
    "mode_select": 20,  # Button 1 - Mode selection
    "start": 21         # Button 2 - Start/Stop
}

# LED Configuration (2 LEDs for signaling)
LED_PINS = {
    "status": 19,       # Built-in LED or external status LED
    "mode": 18          # Mode indicator LED
}

# TB6612FNG Motor Driver Configuration
# Supports PWM speed control and direction
MOTOR_PINS = {
    "left": {
        "forward": 6,    # AIN1
        "backward": 5,   # AIN2
        "pwm": 4,       # PWMA
        "encoder_a": 2, # Left motor encoder A
        "encoder_b": 3  # Left motor encoder B
    },
    "right": {
        "forward": 7,    # BIN1
        "backward": 8,   # BIN2
        "pwm": 9,        # PWMB
        "encoder_a": 0,  # Right motor encoder A
        "encoder_b": 1   # Right motor encoder B
    }
}

# TB6612FNG Control Pin
MOTOR_STANDBY_PIN = 2  # STBY pin - set HIGH to enable motors

# IR Sensor Configuration (3 sensors for wall detection)
# IR sensors typically have a digital output (HIGH when obstacle detected)
IR_SENSOR_PINS = {
    "front": 10,        # Front wall detection
    "left": 12,         # Left wall detection
    "right": 11         # Right wall detection
}

# MPU6050 Gyroscope/Accelerometer Configuration (I2C)
MPU6050_PINS = {
    "sda": 16,          # I2C SDA pin
    "scl": 17,          # I2C SCL pin
    "address": 0x68     # Default MPU6050 I2C address
}

# Legacy PING sensor configuration (kept for reference, can be removed if not used)
# These ultrasonic sensors are replaced by IR sensors
PING_PINS = [
    { # Front
        "trig": 18,
        "echo": 19
    },

    { # Right
        "trig": 26,
        "echo": 27
    },

    { # Back
        "trig": 28,
        "echo": 29
    },

    { # Left
        "trig": 0,
        "echo": 1
    }
]

# Backward compatibility constants for legacy test files
# These map to the new dictionary-based configuration
BUTTON_PIN = BUTTON_PINS["start"]  # Legacy: use start button by default
BUZZER_PIN = 22  # Buzzer pin (PWM-capable pin for buzzer control)
