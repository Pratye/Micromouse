"""
Entrypoint for the project
MicroMouse with MPU6050 gyroscope and IR sensors
"""
# Imports

from machine import Pin
import utime

from config import AXIL_LENGTH, MIN_SENSOR_WIDTH
from config.pins import (
    BUTTON_PINS, LED_PINS, MOTOR_PINS, MOTOR_STANDBY_PIN,
    IR_SENSOR_PINS, MPU6050_PINS, PING_PINS
)
from config.maze import UNIT_SIZE, MAZE_SIZE, SOLUTIONS
from drivers import button, motor
from drivers.mpu6050 import MPU6050
from drivers.ir_sensor import IRSensorArray
from maze import Maze
from robot import Robot

def init_robot():
    """Initialize robot with new hardware configuration"""
    print("=" * 40)
    print("MicroMouse Competition Robot")
    print("=" * 40)
    print("Imported Libraries")

    print("\nInitializing hardware...")

    # LED INITIALIZATION
    led_status = Pin(LED_PINS['status'], Pin.OUT)
    led_mode = Pin(LED_PINS['mode'], Pin.OUT)
    led_status.high()  # Indicate initialization in progress

    # BUTTON INITIALIZATION
    btn_mode = button.Button(BUTTON_PINS['mode_select'])
    btn_start = button.Button(BUTTON_PINS['start'])
    buttons = {
        'mode_select': btn_mode,
        'start': btn_start
    }
    print("✓ Buttons initialized")

    # MOTOR INITIALIZATION with encoder support
    motors = motor.TwoWheel(MOTOR_PINS, AXIL_LENGTH, MOTOR_STANDBY_PIN)
    print("✓ Motors initialized (TB6612FNG with encoders)")

    # SENSOR INITIALIZATION (IR Sensors)
    ir_sensors = IRSensorArray(IR_SENSOR_PINS)
    print("✓ IR sensors initialized")

    # MPU6050 GYROSCOPE INITIALIZATION
    mpu = MPU6050(
        sda_pin=MPU6050_PINS['sda'],
        scl_pin=MPU6050_PINS['scl'],
        address=MPU6050_PINS['address']
    )
    print("✓ MPU6050 gyroscope initialized")

    # MAZE INITIALIZATION
    maze = Maze(MAZE_SIZE)
    print("✓ Maze initialized")

    # ROBOT INITIALIZATION
    robot = Robot(
        btn=buttons,
        motors=motors,
        sensor_collection=ir_sensors,
        mpu6050=mpu,
        maze=maze,
        UNIT_SIZE=UNIT_SIZE,
        SOLUTIONS=SOLUTIONS,
        led_status=led_status,
        led_mode=led_mode
    )

    utime.sleep_ms(200)
    led_status.low()
    print("\n" + "=" * 40)
    print("Pico Initialized Successfully")
    print("=" * 40)

    robot.Start()

def test_motors():
    """Test motor functionality"""
    import motor_test
    motor_test.main()

def test_path_correction():
    """Test path correction with gyroscope"""
    import path_correction_test
    path_correction_test.main()

# Main entry point - choose one:
# init_robot()  # Uncomment to run full robot
# test_motors()  # Uncomment to test motors only
test_path_correction()  # Testing path correction
