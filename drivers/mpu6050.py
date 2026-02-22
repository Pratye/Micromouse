"""
MPU6050 Gyroscope/Accelerometer Driver for MicroPython
Provides heading tracking and path correction for micromouse
"""

from machine import I2C, Pin
from utime import sleep_ms
import math

class MPU6050:
    def __init__(self, sda_pin, scl_pin, address=0x68):
        """
        Initialize MPU6050 sensor

        Args:
            sda_pin: I2C SDA pin number
            scl_pin: I2C SCL pin number
            address: I2C address (default 0x68)
        """
        self.i2c = I2C(0, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=400000)
        self.address = address

        # MPU6050 Registers
        self.PWR_MGMT_1 = 0x6B
        self.GYRO_CONFIG = 0x1B
        self.ACCEL_CONFIG = 0x1C
        self.GYRO_XOUT_H = 0x43
        self.ACCEL_XOUT_H = 0x3B

        # Calibration offsets
        self.gyro_offset_z = 0
        self.accel_offset_x = 0
        self.accel_offset_y = 0

        # Current heading (angle in degrees)
        self.heading = 0.0
        self.last_time = 0

        # Initialize sensor
        self._init_sensor()

    def _init_sensor(self):
        """Initialize MPU6050 with appropriate settings"""
        try:
            # Wake up MPU6050
            self.i2c.writeto_mem(self.address, self.PWR_MGMT_1, b'\x00')
            sleep_ms(100)

            # Set gyroscope sensitivity to +/- 250 deg/s
            self.i2c.writeto_mem(self.address, self.GYRO_CONFIG, b'\x00')

            # Set accelerometer sensitivity to +/- 2g
            self.i2c.writeto_mem(self.address, self.ACCEL_CONFIG, b'\x00')
            sleep_ms(100)

            print("MPU6050 initialized successfully")
        except Exception as e:
            print(f"MPU6050 initialization error: {e}")

    def _read_raw_data(self, addr):
        """Read raw 16-bit data from sensor"""
        high = self.i2c.readfrom_mem(self.address, addr, 1)[0]
        low = self.i2c.readfrom_mem(self.address, addr + 1, 1)[0]

        # Combine high and low bytes
        value = (high << 8) | low

        # Convert to signed value
        if value > 32768:
            value = value - 65536
        return value

    def calibrate(self, samples=100):
        """
        Calibrate gyroscope by taking multiple samples at rest
        Call this when robot is stationary

        Args:
            samples: Number of samples to average for calibration
        """
        print("Calibrating MPU6050... Keep robot stationary!")

        gyro_sum = 0
        accel_x_sum = 0
        accel_y_sum = 0

        for _ in range(samples):
            gyro_sum += self._read_raw_data(self.GYRO_XOUT_H + 4)  # Z-axis gyro
            accel_x_sum += self._read_raw_data(self.ACCEL_XOUT_H)
            accel_y_sum += self._read_raw_data(self.ACCEL_XOUT_H + 2)
            sleep_ms(10)

        self.gyro_offset_z = gyro_sum / samples
        self.accel_offset_x = accel_x_sum / samples
        self.accel_offset_y = accel_y_sum / samples

        print(f"Calibration complete. Gyro offset: {self.gyro_offset_z:.2f}")
        print(f"Accel offsets: X={self.accel_offset_x:.2f}, Y={self.accel_offset_y:.2f}")

    def get_gyro_z(self):
        """Get calibrated Z-axis gyroscope reading (rotation rate in deg/s)"""
        raw = self._read_raw_data(self.GYRO_XOUT_H + 4)
        # Convert to degrees per second (sensitivity: 131 LSB/deg/s for +/- 250 deg/s)
        gyro_z = (raw - self.gyro_offset_z) / 131.0
        return gyro_z

    def get_accel(self):
        """Get calibrated accelerometer readings (x, y, z in g)"""
        accel_x = (self._read_raw_data(self.ACCEL_XOUT_H) - self.accel_offset_x) / 16384.0
        accel_y = (self._read_raw_data(self.ACCEL_XOUT_H + 2) - self.accel_offset_y) / 16384.0
        accel_z = self._read_raw_data(self.ACCEL_XOUT_H + 4) / 16384.0
        return (accel_x, accel_y, accel_z)

    def update_heading(self, dt):
        """
        Update current heading using gyroscope integration

        Args:
            dt: Time elapsed since last update (in seconds)
        """
        gyro_z = self.get_gyro_z()

        # Integrate gyroscope reading to get heading change
        delta_heading = gyro_z * dt
        self.heading += delta_heading

        # Keep heading in range [0, 360)
        self.heading = self.heading % 360

        return self.heading

    def reset_heading(self):
        """Reset heading to 0 degrees"""
        self.heading = 0.0

    def get_heading(self):
        """Get current heading in degrees"""
        return self.heading

    def get_heading_error(self, target_heading):
        """
        Calculate heading error relative to target

        Args:
            target_heading: Desired heading in degrees

        Returns:
            Error in degrees (negative = turn left, positive = turn right)
        """
        error = target_heading - self.heading

        # Normalize error to range [-180, 180]
        while error > 180:
            error -= 360
        while error < -180:
            error += 360

        return error

    def is_straight(self, tolerance=2.0):
        """
        Check if robot is moving straight (within tolerance)

        Args:
            tolerance: Maximum acceptable heading deviation in degrees

        Returns:
            True if heading is within tolerance of 0, 90, 180, or 270 degrees
        """
        # Find nearest cardinal direction
        nearest_cardinal = round(self.heading / 90) * 90
        error = abs(self.heading - nearest_cardinal)

        return error < tolerance


class HeadingController:
    """PID controller for heading correction"""

    def __init__(self, kp=1.0, ki=0.0, kd=0.1):
        """
        Initialize PID controller

        Args:
            kp: Proportional gain
            ki: Integral gain
            kd: Derivative gain
        """
        self.kp = kp
        self.ki = ki
        self.kd = kd

        self.last_error = 0
        self.integral = 0

    def compute(self, error, dt):
        """
        Compute control output

        Args:
            error: Current heading error in degrees
            dt: Time step in seconds

        Returns:
            Control signal (PWM adjustment)
        """
        # Proportional term
        p = self.kp * error

        # Integral term
        self.integral += error * dt
        i = self.ki * self.integral

        # Derivative term
        derivative = (error - self.last_error) / dt if dt > 0 else 0
        d = self.kd * derivative

        self.last_error = error

        return p + i + d

    def reset(self):
        """Reset controller state"""
        self.last_error = 0
        self.integral = 0
