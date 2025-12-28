#!/usr/bin/env python3
"""
PS4Controller Library
A Python library for reading PS4 DualShock 4 controller input from Linux event devices.
"""

import struct


class PS4Controller:
    """
    PS4 DualShock 4 Controller Interface

    Reads input from a PS4 controller via Linux event device (/dev/input/eventX)
    and provides callbacks for button presses and analog inputs.

    Example:
        controller = PS4Controller()
        controller.on_button_press = lambda button: print(f"Button {button} pressed")
        controller.listen()
    """

    # Event types
    EV_SYN = 0
    EV_KEY = 1
    EV_ABS = 3

    # Button event constants
    CROSS = "CROSS"          # X button
    CIRCLE = "CIRCLE"        # O button
    TRIANGLE = "TRIANGLE"    # Triangle button
    SQUARE = "SQUARE"        # Square button
    L1 = "L1"                # Left shoulder button
    R1 = "R1"                # Right shoulder button
    L2 = "L2"                # Left trigger button
    R2 = "R2"                # Right trigger button
    SHARE = "SHARE"          # Share button
    OPTIONS = "OPTIONS"      # Options button
    PS = "PS"                # PlayStation button
    L3 = "L3"                # Left stick click
    R3 = "R3"                # Right stick click

    # D-Pad event constants
    DPAD_UP = "DPAD_UP"
    DPAD_DOWN = "DPAD_DOWN"
    DPAD_LEFT = "DPAD_LEFT"
    DPAD_RIGHT = "DPAD_RIGHT"

    # Analog input constants
    LEFT_STICK_X = "LEFT_STICK_X"
    LEFT_STICK_Y = "LEFT_STICK_Y"
    RIGHT_STICK_X = "RIGHT_STICK_X"
    RIGHT_STICK_Y = "RIGHT_STICK_Y"
    L2_ANALOG = "L2_ANALOG"
    R2_ANALOG = "R2_ANALOG"

    # Internal button code mappings
    _BTN_SOUTH = 304      # Cross/X button
    _BTN_EAST = 305       # Circle button
    _BTN_NORTH = 307      # Triangle button
    _BTN_WEST = 308       # Square button
    _BTN_TL = 310         # L1
    _BTN_TR = 311         # R1
    _BTN_TL2 = 312        # L2
    _BTN_TR2 = 313        # R2
    _BTN_SELECT = 314     # Share button
    _BTN_START = 315      # Options button
    _BTN_MODE = 316       # PS button
    _BTN_THUMBL = 317     # L3 (left stick click)
    _BTN_THUMBR = 318     # R3 (right stick click)

    # Internal axis code mappings
    _ABS_X = 0            # Left stick X
    _ABS_Y = 1            # Left stick Y
    _ABS_Z = 2            # L2 trigger
    _ABS_RX = 3           # Right stick X
    _ABS_RY = 4           # Right stick Y
    _ABS_RZ = 5           # R2 trigger
    _ABS_HAT0X = 16       # D-pad X
    _ABS_HAT0Y = 17       # D-pad Y

    # Button code to constant mapping
    _BUTTON_MAP = {
        _BTN_SOUTH: CROSS,
        _BTN_EAST: CIRCLE,
        _BTN_NORTH: TRIANGLE,
        _BTN_WEST: SQUARE,
        _BTN_TL: L1,
        _BTN_TR: R1,
        _BTN_TL2: L2,
        _BTN_TR2: R2,
        _BTN_SELECT: SHARE,
        _BTN_START: OPTIONS,
        _BTN_MODE: PS,
        _BTN_THUMBL: L3,
        _BTN_THUMBR: R3,
    }

    # Axis code to constant mapping
    _AXIS_MAP = {
        _ABS_X: LEFT_STICK_X,
        _ABS_Y: LEFT_STICK_Y,
        _ABS_Z: L2_ANALOG,
        _ABS_RX: RIGHT_STICK_X,
        _ABS_RY: RIGHT_STICK_Y,
        _ABS_RZ: R2_ANALOG,
    }

    def __init__(self, device_path="/dev/input/event4", deadzone=10):
        """
        Initialize PS4 Controller

        Args:
            device_path (str): Path to the event device (default: /dev/input/event4)
            deadzone (int): Deadzone threshold for analog sticks (0-255, default: 10)
        """
        self.device_path = device_path
        self.deadzone = deadzone
        self._file = None
        self._running = False

        # Callback functions (can be overridden by user)
        self.on_button_press = None      # Called with button constant when pressed
        self.on_button_release = None    # Called with button constant when released
        self.on_dpad_press = None        # Called with DPAD constant when pressed
        self.on_dpad_release = None      # Called with DPAD constant when released
        self.on_analog_change = None     # Called with (analog_constant, value, percentage)

        # State tracking
        self._last_axis_values = {}
        self._button_states = {}
        self._dpad_states = {self.DPAD_UP: False, self.DPAD_DOWN: False,
                            self.DPAD_LEFT: False, self.DPAD_RIGHT: False}

        # Struct format for input_event
        # long int, long int, unsigned short, unsigned short, signed int
        self._FORMAT = 'llHHi'
        self._EVENT_SIZE = struct.calcsize(self._FORMAT)

    def connect(self):
        """Open connection to the controller device"""
        try:
            self._file = open(self.device_path, "rb")
            return True
        except Exception as e:
            raise RuntimeError("Failed to open device {}: {}".format(self.device_path, e))

    def disconnect(self):
        """Close connection to the controller device"""
        if self._file:
            self._file.close()
            self._file = None
        self._running = False

    def _process_button_event(self, code, value):
        """Process button press/release events"""
        button = self._BUTTON_MAP.get(code)
        if not button:
            return

        if value == 1:  # Button pressed
            self._button_states[button] = True
            if self.on_button_press:
                self.on_button_press(button)
        elif value == 0:  # Button released
            self._button_states[button] = False
            if self.on_button_release:
                self.on_button_release(button)

    def _process_dpad_event(self, code, value):
        """Process D-pad events"""
        if code == self._ABS_HAT0X:
            # Horizontal D-pad
            if value == -1:
                self._trigger_dpad(self.DPAD_LEFT, True)
                self._trigger_dpad(self.DPAD_RIGHT, False)
            elif value == 1:
                self._trigger_dpad(self.DPAD_RIGHT, True)
                self._trigger_dpad(self.DPAD_LEFT, False)
            else:
                self._trigger_dpad(self.DPAD_LEFT, False)
                self._trigger_dpad(self.DPAD_RIGHT, False)

        elif code == self._ABS_HAT0Y:
            # Vertical D-pad
            if value == -1:
                self._trigger_dpad(self.DPAD_UP, True)
                self._trigger_dpad(self.DPAD_DOWN, False)
            elif value == 1:
                self._trigger_dpad(self.DPAD_DOWN, True)
                self._trigger_dpad(self.DPAD_UP, False)
            else:
                self._trigger_dpad(self.DPAD_UP, False)
                self._trigger_dpad(self.DPAD_DOWN, False)

    def _trigger_dpad(self, direction, pressed):
        """Trigger D-pad callbacks if state changed"""
        if self._dpad_states[direction] != pressed:
            self._dpad_states[direction] = pressed
            if pressed and self.on_dpad_press:
                self.on_dpad_press(direction)
            elif not pressed and self.on_dpad_release:
                self.on_dpad_release(direction)

    def _process_analog_event(self, code, value):
        """Process analog stick and trigger events"""
        analog_input = self._AXIS_MAP.get(code)
        if not analog_input:
            return

        # Apply deadzone filter
        last_value = self._last_axis_values.get(code, 128)
        if abs(value - last_value) < self.deadzone:
            return

        self._last_axis_values[code] = value

        # Calculate percentage (0-100%)
        percentage = int((value / 255.0) * 100)

        if self.on_analog_change:
            self.on_analog_change(analog_input, value, percentage)

    def listen(self, blocking=True):
        """
        Start listening for controller events

        Args:
            blocking (bool): If True, blocks until stopped. If False, processes one event.

        Returns:
            bool: True if event processed successfully, False otherwise
        """
        if not self._file:
            self.connect()

        self._running = True

        try:
            while self._running:
                event_data = self._file.read(self._EVENT_SIZE)
                if not event_data:
                    break

                (tv_sec, tv_usec, ev_type, code, value) = struct.unpack(self._FORMAT, event_data)

                # Process events
                if ev_type == self.EV_KEY:
                    self._process_button_event(code, value)

                elif ev_type == self.EV_ABS:
                    if code in [self._ABS_HAT0X, self._ABS_HAT0Y]:
                        self._process_dpad_event(code, value)
                    else:
                        self._process_analog_event(code, value)

                if not blocking:
                    return True

        except KeyboardInterrupt:
            self.disconnect()

        return False

    def stop(self):
        """Stop listening for events"""
        self._running = False

    def get_button_state(self, button):
        """
        Get current state of a button

        Args:
            button (str): Button constant (e.g., PS4Controller.CROSS)

        Returns:
            bool: True if button is pressed, False otherwise
        """
        return self._button_states.get(button, False)

    def get_dpad_state(self, direction):
        """
        Get current state of a D-pad direction

        Args:
            direction (str): D-pad constant (e.g., PS4Controller.DPAD_UP)

        Returns:
            bool: True if direction is pressed, False otherwise
        """
        return self._dpad_states.get(direction, False)

    def get_analog_value(self, analog_input):
        """
        Get current value of an analog input

        Args:
            analog_input (str): Analog constant (e.g., PS4Controller.LEFT_STICK_X)

        Returns:
            tuple: (raw_value, percentage) or (None, None) if not available
        """
        # Find the code for this analog input
        code = None
        for k, v in self._AXIS_MAP.items():
            if v == analog_input:
                code = k
                break

        if code is None or code not in self._last_axis_values:
            return (None, None)

        value = self._last_axis_values[code]
        percentage = int((value / 255.0) * 100)
        return (value, percentage)
