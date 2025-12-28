# PS4Controller Library

A Python library for reading PS4 DualShock 4 controller input from Linux event devices (`/dev/input/eventX`).

## Features

- Clean class-based API
- Event-driven callbacks for buttons, D-pad, and analog inputs
- Built-in deadzone filtering for analog sticks
- State tracking for all inputs
- Human-readable event constants

## Installation

Simply copy `ps4controller.py` to your project directory.

## Quick Start

```python
from ps4controller import PS4Controller

# Create controller instance
controller = PS4Controller(device_path="/dev/input/event4", deadzone=10)

# Define callbacks
def on_button_press(button):
    print(f"Button {button} pressed!")

# Register callback
controller.on_button_press = on_button_press

# Start listening
controller.connect()
controller.listen(blocking=True)
```

## API Reference

### Constructor

```python
PS4Controller(device_path="/dev/input/event4", deadzone=10)
```

**Parameters:**
- `device_path` (str): Path to the event device (default: `/dev/input/event4`)
- `deadzone` (int): Deadzone threshold for analog sticks 0-255 (default: 10)

### Button Constants

```python
PS4Controller.CROSS          # X button
PS4Controller.CIRCLE         # O button
PS4Controller.TRIANGLE       # Triangle button
PS4Controller.SQUARE         # Square button
PS4Controller.L1             # Left shoulder button
PS4Controller.R1             # Right shoulder button
PS4Controller.L2             # Left trigger button (digital)
PS4Controller.R2             # Right trigger button (digital)
PS4Controller.L3             # Left stick click
PS4Controller.R3             # Right stick click
PS4Controller.SHARE          # Share button
PS4Controller.OPTIONS        # Options button
PS4Controller.PS             # PlayStation button
```

### D-Pad Constants

```python
PS4Controller.DPAD_UP
PS4Controller.DPAD_DOWN
PS4Controller.DPAD_LEFT
PS4Controller.DPAD_RIGHT
```

### Analog Input Constants

```python
PS4Controller.LEFT_STICK_X   # Left stick horizontal (0-255)
PS4Controller.LEFT_STICK_Y   # Left stick vertical (0-255)
PS4Controller.RIGHT_STICK_X  # Right stick horizontal (0-255)
PS4Controller.RIGHT_STICK_Y  # Right stick vertical (0-255)
PS4Controller.L2_ANALOG      # L2 trigger analog (0-255)
PS4Controller.R2_ANALOG      # R2 trigger analog (0-255)
```

### Callbacks

#### on_button_press(button)
Called when a button is pressed.
- **Parameters:** `button` (str) - Button constant

#### on_button_release(button)
Called when a button is released.
- **Parameters:** `button` (str) - Button constant

#### on_dpad_press(direction)
Called when a D-pad direction is pressed.
- **Parameters:** `direction` (str) - D-pad constant

#### on_dpad_release(direction)
Called when a D-pad direction is released.
- **Parameters:** `direction` (str) - D-pad constant

#### on_analog_change(analog_input, value, percentage)
Called when an analog input changes significantly (exceeds deadzone).
- **Parameters:**
  - `analog_input` (str) - Analog constant
  - `value` (int) - Raw value (0-255)
  - `percentage` (int) - Percentage value (0-100)

### Methods

#### connect()
Open connection to the controller device.
```python
controller.connect()
```

#### disconnect()
Close connection to the controller device.
```python
controller.disconnect()
```

#### listen(blocking=True)
Start listening for controller events.
```python
controller.listen(blocking=True)  # Blocks until stopped
controller.listen(blocking=False)  # Process one event and return
```

#### stop()
Stop listening for events (use in another thread).
```python
controller.stop()
```

#### get_button_state(button)
Get current state of a button.
```python
is_pressed = controller.get_button_state(PS4Controller.CROSS)
```
**Returns:** bool - True if pressed, False otherwise

#### get_dpad_state(direction)
Get current state of a D-pad direction.
```python
is_pressed = controller.get_dpad_state(PS4Controller.DPAD_UP)
```
**Returns:** bool - True if pressed, False otherwise

#### get_analog_value(analog_input)
Get current value of an analog input.
```python
value, percentage = controller.get_analog_value(PS4Controller.LEFT_STICK_X)
```
**Returns:** tuple - (raw_value, percentage) or (None, None) if not available

## Examples

### Example 1: Print All Events

```python
from ps4controller import PS4Controller

controller = PS4Controller()

controller.on_button_press = lambda btn: print(f"Button {btn} pressed")
controller.on_button_release = lambda btn: print(f"Button {btn} released")
controller.on_dpad_press = lambda dir: print(f"D-pad {dir} pressed")
controller.on_analog_change = lambda inp, val, pct: print(f"{inp}: {val} ({pct}%)")

controller.connect()
controller.listen()
```

### Example 2: Control Robot with Analog Sticks

```python
from ps4controller import PS4Controller

controller = PS4Controller(deadzone=20)

def on_analog_change(analog_input, value, percentage):
    if analog_input == PS4Controller.LEFT_STICK_Y:
        # Forward/backward control
        speed = (value - 128) * 2  # Convert to -256 to 256
        print(f"Speed: {speed}")

    elif analog_input == PS4Controller.RIGHT_STICK_X:
        # Left/right steering
        steering = (value - 128) * 2
        print(f"Steering: {steering}")

controller.on_analog_change = on_analog_change
controller.connect()
controller.listen()
```

### Example 3: Handle Specific Buttons

```python
from ps4controller import PS4Controller

controller = PS4Controller()

def on_button_press(button):
    if button == PS4Controller.CROSS:
        print("Jump!")
    elif button == PS4Controller.SQUARE:
        print("Attack!")
    elif button == PS4Controller.TRIANGLE:
        print("Special move!")
    elif button == PS4Controller.PS:
        print("Pause game")
        controller.stop()

controller.on_button_press = on_button_press
controller.connect()
controller.listen()
```

### Example 4: Query Button States

```python
from ps4controller import PS4Controller

controller = PS4Controller()

def check_combo():
    if (controller.get_button_state(PS4Controller.L1) and
        controller.get_button_state(PS4Controller.R1)):
        print("L1+R1 combo activated!")

def on_button_press(button):
    check_combo()

controller.on_button_press = on_button_press
controller.connect()
controller.listen()
```

## Finding Your Controller Device

If `/dev/input/event4` doesn't work, find your controller:

```bash
# List all input devices
cat /proc/bus/input/devices

# Or use evtest (if installed)
evtest

# Use a stable device path
ls /dev/input/by-id/
```

Then update the device path:
```python
controller = PS4Controller(device_path="/dev/input/event3")
```

## Troubleshooting

### Permission Denied
You may need to run with sudo or add your user to the `input` group:
```bash
sudo usermod -a -G input $USER
```

### Controller Not Recognized
Make sure your controller is connected and recognized by Linux:
```bash
dmesg | grep -i "sony\|dualshock"
```

### Analog Sticks Too Sensitive
Increase the deadzone value:
```python
controller = PS4Controller(deadzone=20)  # Higher = less sensitive
```

## License

This library is provided as-is for educational and robotics projects.
