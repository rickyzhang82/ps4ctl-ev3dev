#!/usr/bin/env pybricks-micropython

from pybricks.ev3devices import (
    Motor,
    TouchSensor,
    ColorSensor,
    InfraredSensor,
    UltrasonicSensor,
    GyroSensor,
)
from pybricks.parameters import (
    Port,
    Stop,
    Direction,
    Button,
    Color,
    SoundFile,
    ImageFile,
    Align,
)
from pybricks.tools import print, wait, StopWatch

from ps4controller import PS4Controller


# A helper function for converting stick values (0 - 255)
# to more usable numbers (-100 - 100)
def scale(val, src, dst):
    """
    Scale the given value from the scale of src to the scale of dst.

    val: float or int
    src: tuple
    dst: tuple

    example: print(scale(99, (0.0, 99.0), (-1.0, +1.0)))
    """
    return (float(val - src[0]) / (src[1] - src[0])) * (dst[1] - dst[0]) + dst[0]


# Create PS4 controller instance
controller = PS4Controller(device_path="/dev/input/event4", deadzone=10)


# Event callbacks
def on_button_press(button):
    """Called when any button is pressed"""
    print("[BUTTON] {} PRESSED".format(button))


def on_button_release(button):
    """Called when any button is released"""
    print("[BUTTON] {} RELEASED".format(button))


def on_dpad_press(direction):
    """Called when D-pad direction is pressed"""
    print("[D-PAD] {} PRESSED".format(direction))


def on_dpad_release(direction):
    """Called when D-pad direction is released"""
    print("[D-PAD] {} RELEASED".format(direction))


def on_analog_change(analog_input, value, percentage):
    """Called when analog stick or trigger value changes"""
    print("[ANALOG] {}: {} ({}%)".format(analog_input, value, percentage))


# Register callbacks
controller.on_button_press = on_button_press
controller.on_button_release = on_button_release
controller.on_dpad_press = on_dpad_press
controller.on_dpad_release = on_dpad_release
controller.on_analog_change = on_analog_change


# Main program
print("=" * 50)
print("PS4 Controller Reader")
print("=" * 50)
print("Reading from: {}".format(controller.device_path))
print("Press Ctrl+C to exit")
print("=" * 50)

try:
    # Connect and start listening
    controller.connect()
    controller.listen(blocking=True)

except KeyboardInterrupt:
    print("\n" + "=" * 50)
    print("Exiting...")
    print("=" * 50)

finally:
    controller.disconnect()
