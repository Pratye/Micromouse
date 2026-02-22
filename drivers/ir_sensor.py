"""
IR Sensor Driver for MicroPython
Digital IR sensors for wall detection in micromouse
"""

from machine import Pin
from utime import sleep_ms


class IRSensor:
    """Single IR sensor for wall detection"""

    def __init__(self, pin):
        """
        Initialize IR sensor

        Args:
            pin: GPIO pin number for sensor
        """
        self.sensor = Pin(pin, Pin.IN)

    def is_wall_detected(self):
        """
        Check if wall is detected

        Returns:
            True if wall/obstacle detected, False otherwise
        """
        # IR sensors typically output HIGH (1) when obstacle detected
        # Adjust logic if your sensors are active-low
        return self.sensor.value() == 1

    def read(self):
        """
        Read raw sensor value

        Returns:
            1 if obstacle detected, 0 otherwise
        """
        return self.sensor.value()


class IRSensorArray:
    """Collection of IR sensors for micromouse navigation"""

    def __init__(self, sensor_pins):
        """
        Initialize IR sensor array

        Args:
            sensor_pins: Dictionary with keys 'front', 'left', 'right'
                        containing pin numbers
        """
        self.sensors = {
            'front': IRSensor(sensor_pins['front']),
            'left': IRSensor(sensor_pins['left']),
            'right': IRSensor(sensor_pins['right'])
        }

    def read_all(self):
        """
        Read all sensors

        Returns:
            Dictionary with sensor readings: {'front': bool, 'left': bool, 'right': bool}
        """
        return {
            'front': self.sensors['front'].is_wall_detected(),
            'left': self.sensors['left'].is_wall_detected(),
            'right': self.sensors['right'].is_wall_detected()
        }

    def get_walls(self):
        """
        Get wall detection status for all directions

        Returns:
            Tuple (front_wall, left_wall, right_wall) as boolean values
        """
        readings = self.read_all()
        return (readings['front'], readings['left'], readings['right'])

    def is_front_clear(self):
        """Check if front path is clear"""
        return not self.sensors['front'].is_wall_detected()

    def is_left_clear(self):
        """Check if left path is clear"""
        return not self.sensors['left'].is_wall_detected()

    def is_right_clear(self):
        """Check if right path is clear"""
        return not self.sensors['right'].is_wall_detected()

    def get_available_directions(self):
        """
        Get list of available directions (no wall detected)

        Returns:
            List of available directions: ['front', 'left', 'right']
        """
        available = []
        readings = self.read_all()

        if not readings['front']:
            available.append('front')
        if not readings['left']:
            available.append('left')
        if not readings['right']:
            available.append('right')

        return available

    def calibrate(self, samples=10):
        """
        Calibrate sensors (optional - for analog IR sensors)
        For digital sensors, this can be used to verify functionality

        Args:
            samples: Number of samples to test
        """
        print("Testing IR sensors...")

        for i in range(samples):
            readings = self.read_all()
            print(f"Sample {i+1}: Front={readings['front']}, Left={readings['left']}, Right={readings['right']}")
            sleep_ms(100)

        print("IR sensor test complete")
