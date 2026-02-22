from machine import Pin, PWM
from utime import sleep_ms, ticks_ms, ticks_diff

from config import L_MOTOR_DRIFT, R_MOTOR_DRIFT


class Encoder:
    """Rotary encoder for motor feedback"""

    def __init__(self, pin_a, pin_b):
        """
        Initialize encoder

        Args:
            pin_a: Encoder channel A pin
            pin_b: Encoder channel B pin
        """
        self.pin_a = Pin(pin_a, Pin.IN, Pin.PULL_UP)
        self.pin_b = Pin(pin_b, Pin.IN, Pin.PULL_UP)
        self.count = 0
        self.last_state_a = self.pin_a.value()

        # Set up interrupt on encoder channel A
        self.pin_a.irq(trigger=Pin.IRQ_RISING | Pin.IRQ_FALLING, handler=self._encoder_callback)

    def _encoder_callback(self, pin):
        """Interrupt handler for encoder"""
        state_a = self.pin_a.value()
        state_b = self.pin_b.value()

        # Determine direction based on quadrature encoding
        if state_a != self.last_state_a:
            if state_a != state_b:
                self.count += 1
            else:
                self.count -= 1

        self.last_state_a = state_a

    def get_count(self):
        """Get current encoder count"""
        return self.count

    def reset(self):
        """Reset encoder count to zero"""
        self.count = 0


class Motor:
    def __init__(self, pins):
        """
        Initialize motor with encoder support

        Args:
            pins: Dictionary with 'forward', 'backward', 'encoder_a', 'encoder_b' pins
        """
        self.forward = PWM(Pin(pins["forward"]))
        self.backward = PWM(Pin(pins["backward"]))

        # Initialize encoder if pins provided
        if "encoder_a" in pins and "encoder_b" in pins:
            self.encoder = Encoder(pins["encoder_a"], pins["encoder_b"])
        else:
            self.encoder = None

        # Set PWM frequency
        self.forward.freq(1000)
        self.backward.freq(1000)

    def set(self, pwm):
        """
        Set motor PWM value

        Args:
            pwm: PWM value (positive=forward, negative=backward, 0=stop)
        """
        if pwm >= 0:
            self.forward.duty_u16(int(pwm))
            self.backward.duty_u16(0)
        else:
            self.backward.duty_u16(int(-pwm))
            self.forward.duty_u16(0)

    def get_encoder_count(self):
        """Get encoder count (if encoder exists)"""
        if self.encoder:
            return self.encoder.get_count()
        return 0

    def reset_encoder(self):
        """Reset encoder count"""
        if self.encoder:
            self.encoder.reset()

class TwoWheel:
    """Two-wheel differential drive motor controller with encoder support"""

    def __init__(self, pins, axil_length, standby_pin=None):
        """
        Initialize two-wheel motor system

        Args:
            pins: Dictionary with 'left' and 'right' motor pin configurations
            axil_length: Distance between wheels (cm)
            standby_pin: TB6612FNG standby pin (set HIGH to enable motors)
        """
        self.l_motor = Motor(pins["left"])
        self.r_motor = Motor(pins["right"])
        self.width = axil_length

        # Initialize standby pin for TB6612FNG
        if standby_pin is not None:
            self.standby = Pin(standby_pin, Pin.OUT)
            self.standby.high()  # Enable motors
        else:
            self.standby = None

    def rot(self, pwm, r):
        """
        Rotate motors with specified turning radius

        Args:
            pwm: Base PWM value
            r: Turning radius (0=rotate in place, positive=right turn, negative=left turn)
        """
        if r == 0:
            lpwm = pwm
            rpwm = pwm
        elif r > 0:
            lpwm = pwm
            rpwm = -( r-self.width/2 )/( r+self.width/2 ) * pwm
        elif r < 0:
            lpwm = -( r+self.width/2)/( r-self.width/2 ) * pwm
            rpwm = pwm

        self.l_motor.set(int(L_MOTOR_DRIFT*lpwm))
        self.r_motor.set(int(R_MOTOR_DRIFT*rpwm))

    def straight(self, pwm):
        """
        Move straight forward/backward

        Args:
            pwm: PWM value (positive=forward, negative=backward)
        """
        self.l_motor.set(int(L_MOTOR_DRIFT*pwm))
        self.r_motor.set(-int(R_MOTOR_DRIFT*pwm))

    def stop(self, jerk=0):
        """
        Stop both motors

        Args:
            jerk: Apply brief reverse PWM for quick stop
        """
        if jerk:
            self.l_motor.set(int(jerk*20000))
            self.r_motor.set(int(-jerk*20000))
            sleep_ms(20)

        self.l_motor.set(0)
        self.r_motor.set(0)

    def get_encoder_counts(self):
        """
        Get encoder counts from both motors

        Returns:
            Tuple (left_count, right_count)
        """
        return (self.l_motor.get_encoder_count(), self.r_motor.get_encoder_count())

    def reset_encoders(self):
        """Reset both encoder counts to zero"""
        self.l_motor.reset_encoder()
        self.r_motor.reset_encoder()

    def move_distance(self, pwm, distance_cm, counts_per_cm):
        """
        Move specified distance using encoder feedback

        Args:
            pwm: PWM value for movement
            distance_cm: Distance to move in centimeters
            counts_per_cm: Encoder counts per centimeter of travel
        """
        target_counts = int(distance_cm * counts_per_cm)
        self.reset_encoders()

        # Move until target reached
        while True:
            left_count, right_count = self.get_encoder_counts()
            avg_count = (abs(left_count) + abs(right_count)) / 2

            if avg_count >= target_counts:
                break

            self.straight(pwm)
            sleep_ms(10)

        self.stop()

    def rotate_degrees(self, pwm, degrees, counts_per_degree):
        """
        Rotate specified number of degrees using encoder feedback

        Args:
            pwm: PWM value for rotation
            degrees: Degrees to rotate (positive=CCW, negative=CW)
            counts_per_degree: Encoder counts per degree of rotation
        """
        target_counts = int(abs(degrees) * counts_per_degree)
        self.reset_encoders()

        # Determine rotation direction
        rot_pwm = pwm if degrees > 0 else -pwm

        # Rotate until target reached
        while True:
            left_count, right_count = self.get_encoder_counts()
            avg_count = (abs(left_count) + abs(right_count)) / 2

            if avg_count >= target_counts:
                break

            self.rot(rot_pwm, 0)  # Rotate in place
            sleep_ms(10)

        self.stop()
