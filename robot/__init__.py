import utime
from utime import ticks_ms, ticks_diff
from config import ROT_PWM, ROT_TIME, CRAWL_PWM, CRAWL_VEL

class Direction:
    UP = 1
    DOWN = 3
    LEFT = 0
    RIGHT = 2

class State:
    CRAWL = 0
    HOMING = 1
    DASH = 2
    DASH_BACK = 3

directions = [(1,0), (0,-1), (-1,0), (0,1)]

class Robot:
    def __init__(self, btn, motors, sensor_collection, mpu6050, maze, UNIT_SIZE, SOLUTIONS, led_status, led_mode):
        """
        Initialize Robot with new hardware configuration

        Args:
            btn: Button controller (dictionary with 'mode_select' and 'start' buttons)
            motors: TwoWheel motor controller with encoder support
            sensor_collection: IR sensor array or ping sensor collection
            mpu6050: MPU6050 gyroscope/accelerometer for heading control
            maze: Maze object for pathfinding
            UNIT_SIZE: Size of maze cells
            SOLUTIONS: Goal positions
            led_status: Status LED pin object
            led_mode: Mode LED pin object
        """
        self._btn = btn
        self._motors = motors
        self._sensors = sensor_collection
        self._mpu = mpu6050
        self._maze = maze
        self.UNIT_SIZE = UNIT_SIZE
        self.SOLUTIONS = SOLUTIONS
        self._led_status = led_status
        self._led_mode = led_mode

        # Path correction parameters
        self.heading_correction_enabled = True
        self.target_heading = 0.0
        self.last_update_time = ticks_ms()

        # Encoder calibration (adjust based on your motors)
        self.encoder_counts_per_cm = 10  # TODO: Calibrate this value
        self.encoder_counts_per_degree = 5  # TODO: Calibrate this value

        self.pos = (0,0)
        self.orientation = Direction.LEFT

        self.state = None
        self.enroute_state = False
        self.enroute_path = []

        self.walls = {'front': False, 'left': False, 'right': False}

        self.anchor_pos = self.pos

    def Start(self):
        """Start robot operation"""
        # Blink status LED to indicate ready
        for _ in range(3):
            self._led_status.high()
            utime.sleep_ms(200)
            self._led_status.low()
            utime.sleep_ms(200)

        # Calibrate MPU6050
        print("Calibrating gyroscope...")
        self._mpu.calibrate(100)
        self._mpu.reset_heading()

        # Wait to start until button is pressed
        print("Press start button to begin...")
        while not self._btn['start'].isPressed:
            utime.sleep_ms(100)

        self._led_status.high()
        utime.sleep(1)

        self._start_crawl()
        self._loop()

    def _loop(self):
        """Main control loop"""
        while True:
            # Update gyroscope heading
            current_time = ticks_ms()
            dt = ticks_diff(current_time, self.last_update_time) / 1000.0  # Convert to seconds
            self.last_update_time = current_time

            if dt > 0:
                self._mpu.update_heading(dt)

            # Update sensor values
            self._update_sensors()
            print(f"Walls: {self.walls}")
            print(f"Position: {self.pos}")
            print(f"Heading: {self._mpu.get_heading():.1f}°")

            # Check for mode button press
            if self._btn['mode_select'].isPressed:
                print("Mode button pressed - rotating")
                utime.sleep_ms(500)  # Debounce
                self._rot_ccw(phantom=True)

            # Run logic for the current state
            if self.enroute_state:
                self._enroute()
            else:
                if self.state == State.CRAWL:
                    self._crawl()
                elif self.state == State.HOMING:
                    self._homing()
                elif self.state == State.DASH:
                    self._dash()
                elif self.state == State.DASH_BACK:
                    self._homing()

            utime.sleep_ms(100)
            print()

    def _start_crawl(self):
        """Start maze exploration (crawl) mode"""
        self.state = State.CRAWL
        self._led_mode.high()  # Indicate crawl mode
        print("Starting CRAWL mode")

    def _crawl(self):
        self._maze.setVisited(self.pos)

        went = False
        for k in range(4):
            if not self.prox[k]: # TODO: Check if not visited
                self._move((self.orientation+k)%4)
                went = True

        if not went:
            targets = self._maze.getUnvisited()

            if not targets:
                self._start_homing()
                targets = [(0,0)]

            self.enroute_state = True
            self.enroute_path = self._maze.solvePath(self.pos, targets)

    def _start_homing(self):
        """Start return to home mode"""
        self.state = State.HOMING
        self._led_mode.low()  # Change LED state
        print("Starting HOMING mode")

    def _start_dash_back(self):
        """Start dash back mode"""
        self.state = State.DASH_BACK

    def _homing(self):
        """Homing logic - transition to dash"""
        self._start_dash()

    def _start_dash(self):
        """Start fast run mode"""
        self.state = State.DASH
        print("Starting DASH mode")
        # Blink LED rapidly for dash mode
        for _ in range(5):
            self._led_mode.toggle()
            utime.sleep_ms(100)

    def _dash(self):
        self.enroute_path = self._maze.solvePath(self.pos, self.SOLUTIONS)
        self.enroute_state = True

    def _update_sensors(self):
        """Update sensor readings (IR or ultrasonic)"""
        # Check if using IR sensors or ultrasonic
        if hasattr(self._sensors, 'get_walls'):
            # IR sensor array
            front, left, right = self._sensors.get_walls()
            self.walls = {'front': front, 'left': left, 'right': right}
        else:
            # Ultrasonic sensors (legacy)
            self.ping = self._sensors.ping()
            self.prox = self._sensors.getProx()
            # Convert prox to wall format (assuming 4-sensor setup: front, right, back, left)
            if len(self.prox) >= 4:
                self.walls = {
                    'front': self.prox[0],
                    'right': self.prox[1],
                    'left': self.prox[3]
                }

    def _reset_anchor(self):
        self.anchor_pos = self.pos
        self.anchor_time = utime.ticks_ms()

    def _move(self, direction):
        """
        Move robot in specified direction with gyroscope correction

        Args:
            direction: Target direction (0=LEFT, 1=UP, 2=RIGHT, 3=DOWN)
        """
        # Orient the robot to face the target direction
        print(f"Moving to direction: {direction}")
        if (direction + self.orientation) % 2:
            self._rot_ccw()

        # Set target heading based on new orientation
        self.target_heading = self.orientation * 90.0

        # Calculate movement distance
        distance = self.UNIT_SIZE[direction % 2]
        print(f"Moving {distance} cm")

        # Move with gyroscope correction
        start_time = ticks_ms()
        dur = distance * 1000 / CRAWL_VEL  # Duration in milliseconds

        # PID gains for heading correction
        kp = 50.0  # Proportional gain (adjust based on testing)

        while ticks_diff(ticks_ms(), start_time) <= dur:
            # Update heading
            current_time = ticks_ms()
            dt = ticks_diff(current_time, self.last_update_time) / 1000.0
            self.last_update_time = current_time

            if dt > 0:
                self._mpu.update_heading(dt)

            # Calculate heading error
            heading_error = self._mpu.get_heading_error(self.target_heading)

            # Apply heading correction
            correction = int(kp * heading_error)
            correction = max(-10000, min(10000, correction))  # Limit correction

            # Adjust motor speeds based on heading error
            if self.orientation == direction:
                # Moving forward
                left_pwm = int(L_MOTOR_DRIFT * CRAWL_PWM) - correction
                right_pwm = -int(R_MOTOR_DRIFT * CRAWL_PWM) - correction

                self._motors.l_motor.set(left_pwm)
                self._motors.r_motor.set(right_pwm)
            else:
                # Moving backward
                left_pwm = -int(L_MOTOR_DRIFT * CRAWL_PWM) + correction
                right_pwm = int(R_MOTOR_DRIFT * CRAWL_PWM) + correction

                self._motors.l_motor.set(left_pwm)
                self._motors.r_motor.set(right_pwm)

            self._update_sensors()
            utime.sleep_ms(10)

        self._motors.stop()

        # Update position
        delta = directions[direction]
        self.pos = (self.pos[0] + delta[0], self.pos[1] + delta[1])

        self._reset_anchor()
        print(f"New position: {self.pos}")

    def _rot_ccw(self, phantom=False):
        """
        Rotate counter-clockwise 90 degrees

        Args:
            phantom: If True, only update orientation without physical rotation
        """
        if not phantom:
            # Perform physical rotation
            print("Rotating 90° CCW")
            self._motors.rot(-ROT_PWM, 0)
            utime.sleep_ms(ROT_TIME)
            self._motors.stop()

            # Update expected heading after rotation
            self.target_heading = (self.target_heading + 90) % 360

        # Update orientation
        self.orientation = (self.orientation + 1) % 4
        self._reset_anchor()
        print(f"New orientation: {self.orientation}, Target heading: {self.target_heading}°")

    def _enroute(self):
        if self.pos in self.enroute_path:
            delta = (self.enroute_path[self.pos][0]-self.pos[0], self.enroute_path[self.pos][1]-self.pos[1])
            direction = directions.index(delta)
            self._move(direction)
        else:
            raise Exception("The robutt is off track")
