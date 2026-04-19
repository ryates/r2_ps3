from __future__ import annotations
"""
Sabertooth packet serial motor driver — Python port of the .NET library.

Requires pyserial: pip install pyserial
"""

import serial
import threading
import time


class PacketSabertooth:
    """
    Controls a Sabertooth or SyRen motor driver in Packet Serial mode.

    Packet format (4 bytes):
        [address] [command] [value] [checksum]
    where checksum = (address + command + value) & 0x7F
    """

    MIN_ADDRESS = 128
    MAX_ADDRESS = 255

    _BAUD_RATE_MAP = {
        2400: 1,
        9600: 2,
        19200: 3,
        38400: 4,
        115200: 5,
    }

    def __init__(self, port: str | None = None, baud_rate: int = 9600, address: int = 128):
        """
        Parameters
        ----------
        port      : Serial port name (e.g. '/dev/ttyUSB0' or 'COM2').
                    Pass None to open later with open().
        baud_rate : Baud rate (default 9600).
        address   : Driver address, 128-255 (default 128).
        """
        self._address = None
        self.address = address  # validated via property setter
        self._serial: serial.Serial | None = None
        self._lock = threading.Lock()

        if port is not None:
            self.open(port, baud_rate)

    # ------------------------------------------------------------------
    # Connection management
    # ------------------------------------------------------------------

    def open(self, port: str, baud_rate: int = 9600) -> None:
        """Open the serial port."""
        self._serial = serial.Serial(port, baud_rate, timeout=1)

    def close(self) -> None:
        """Close the serial port."""
        if self._serial and self._serial.is_open:
            self._serial.close()

    @property
    def is_open(self) -> bool:
        return self._serial is not None and self._serial.is_open

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    # ------------------------------------------------------------------
    # Address property
    # ------------------------------------------------------------------

    @property
    def address(self) -> int:
        return self._address

    @address.setter
    def address(self, value: int) -> None:
        if not (self.MIN_ADDRESS <= value <= self.MAX_ADDRESS):
            raise ValueError(
                f"address must be {self.MIN_ADDRESS}-{self.MAX_ADDRESS}, got {value}"
            )
        self._address = value

    # ------------------------------------------------------------------
    # Core motor control
    # ------------------------------------------------------------------

    def motor(self, motor_number: int, power: int) -> None:
        """
        Set individual motor power.

        Parameters
        ----------
        motor_number : 1 or 2
        power        : -127 to 127 (negative = reverse, 0 = stop, positive = forward)
        """
        if motor_number < 1 or motor_number > 2:
            return
        self._throttle_command(0 if motor_number == 1 else 4, power)

    def drive(self, power: int) -> None:
        """
        Set forward/reverse drive power (mixed/differential mode).

        Parameters
        ----------
        power : -127 to 127 (negative = reverse, positive = forward)
        """
        self._throttle_command(8, power)

    def turn(self, power: int) -> None:
        """
        Set left/right turn power (mixed/differential mode).

        Parameters
        ----------
        power : -127 to 127 (negative = left, positive = right)
        """
        self._throttle_command(10, power)

    def stop(self) -> None:
        """Stop both motors."""
        self.motor(1, 0)
        self.motor(2, 0)

    # ------------------------------------------------------------------
    # Configuration
    # ------------------------------------------------------------------

    def autobaud(self, do_not_wait: bool = False) -> None:
        """
        Send the autobaud character (0xAA) so the driver can detect baud rate.
        Not needed for V2 controllers — use set_baud_rate() instead.
        """
        if not do_not_wait:
            time.sleep(1.5)
        with self._lock:
            self._serial.write(bytes([0xAA]))
        if not do_not_wait:
            time.sleep(0.5)

    def set_baud_rate(self, baud_rate: int) -> None:
        """
        Persist a new baud rate to EEPROM (driver restarts after this).

        Parameters
        ----------
        baud_rate : 2400, 9600, 19200, 38400, or 115200
        """
        if baud_rate not in self._BAUD_RATE_MAP:
            raise ValueError(f"Unsupported baud rate: {baud_rate}")
        self.command(15, self._BAUD_RATE_MAP[baud_rate])
        time.sleep(0.5)

    def set_min_voltage(self, value: int) -> None:
        """Set minimum battery voltage (0-120, units per driver manual)."""
        self.command(2, value)

    def set_max_voltage(self, value: int) -> None:
        """Set maximum battery voltage (0-127, persisted to EEPROM)."""
        self.command(3, value)

    def set_deadband(self, value: int) -> None:
        """
        Set motor deadband (0-127, persisted to EEPROM).
        0 resets to default (3).
        """
        self.command(17, value)

    def set_ramping(self, value: int) -> None:
        """Set motor ramping (0-80, persisted to EEPROM; consult driver manual)."""
        self.command(18, value)

    def set_timeout(self, milliseconds: int) -> None:
        """
        Set serial timeout (0-12700 ms, rounded up to nearest 100 ms).
        If no packet is received within this window the driver stops motors.
        """
        if not (0 <= milliseconds <= 12700):
            raise ValueError("milliseconds must be 0-12700")
        self.command(14, (milliseconds + 99) // 100)

    # ------------------------------------------------------------------
    # Low-level packet send
    # ------------------------------------------------------------------

    def command(self, cmd: int, value: int) -> None:
        """
        Send a raw 4-byte packet to the driver.

        Parameters
        ----------
        cmd   : 0-127
        value : 0-127
        """
        if not (0 <= cmd <= 127):
            raise ValueError(f"cmd must be 0-127, got {cmd}")
        if not (0 <= value <= 127):
            raise ValueError(f"value must be 0-127, got {value}")
        checksum = (self._address + cmd + value) & 0x7F
        packet = bytes([self._address, cmd, value, checksum])
        with self._lock:
            self._serial.write(packet)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _throttle_command(self, forward_cmd: int, power: int) -> None:
        """Send a forward/reverse throttle command pair for the given power."""
        power = max(-126, min(126, power))
        if power >= 0:
            self.command(forward_cmd, power)
        else:
            self.command(forward_cmd + 1, -power)

