#!/usr/bin/env python3
"""
PS4Controller Library - Example Usage

This example demonstrates all features of the PS4Controller library.
"""

from ps4controller import PS4Controller


def main():
    # Create controller with custom deadzone
    controller = PS4Controller(device_path="/dev/input/event4", deadzone=15)

    print("=" * 60)
    print("PS4 Controller Library - Example")
    print("=" * 60)
    print("This example shows all controller events.")
    print("")
    print("Try:")
    print("  - Press buttons (Cross, Circle, Triangle, Square, etc.)")
    print("  - Use D-pad directions")
    print("  - Move analog sticks")
    print("  - Press L2/R2 triggers")
    print("")
    print("Press Ctrl+C to exit")
    print("=" * 60)
    print("")

    # Button press callback
    def on_button_press(button):
        print("[BUTTON PRESS]   {}".format(button))

        # Example: Handle specific buttons
        if button == PS4Controller.PS:
            print("  -> PS button pressed! Exiting...")
            controller.stop()

    # Button release callback
    def on_button_release(button):
        print("[BUTTON RELEASE] {}".format(button))

    # D-pad press callback
    def on_dpad_press(direction):
        print("[DPAD PRESS]     {}".format(direction))

    # D-pad release callback
    def on_dpad_release(direction):
        print("[DPAD RELEASE]   {}".format(direction))

    # Analog change callback
    def on_analog_change(analog_input, value, percentage):
        print("[ANALOG]         {:<16} = {:3d} ({}%)".format(
            analog_input, value, percentage))

        # Example: Convert stick values to direction
        if analog_input == PS4Controller.LEFT_STICK_X:
            if value < 100:
                direction = "LEFT"
            elif value > 155:
                direction = "RIGHT"
            else:
                direction = "CENTER"
            print("  -> Left stick horizontal: {}".format(direction))

        elif analog_input == PS4Controller.LEFT_STICK_Y:
            if value < 100:
                direction = "UP"
            elif value > 155:
                direction = "DOWN"
            else:
                direction = "CENTER"
            print("  -> Left stick vertical: {}".format(direction))

    # Register all callbacks
    controller.on_button_press = on_button_press
    controller.on_button_release = on_button_release
    controller.on_dpad_press = on_dpad_press
    controller.on_dpad_release = on_dpad_release
    controller.on_analog_change = on_analog_change

    try:
        # Connect and start listening
        controller.connect()
        controller.listen(blocking=True)

    except KeyboardInterrupt:
        print("\n" + "=" * 60)
        print("Interrupted by user")

    except Exception as e:
        print("\nError: {}".format(e))

    finally:
        print("Disconnecting controller...")
        controller.disconnect()
        print("=" * 60)
        print("Goodbye!")
        print("=" * 60)


if __name__ == "__main__":
    main()
