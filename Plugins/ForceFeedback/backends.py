"""Force feedback backend abstraction.

This module isolates the platform specific parts of talking to a physical
steering wheel (a Logitech G29 / G27 / G920 or any DirectInput / evdev wheel).

Three backends are implemented, tried in this order of preference:

1. ``LogitechBackend`` - Windows, uses the official Logitech Steering Wheel SDK
   (``LogitechSteeringWheelEnginesWrapper.dll``). This is the best option for a
   G29: it exposes a real constant force and a spring effect that we can update
   every frame.
2. ``EvdevBackend`` - Linux, uses the kernel force feedback API through the
   ``evdev`` package (``FF_CONSTANT``). The ``hid-logitech-hidpp`` driver
   exposes the G29 as a normal force feedback device.
3. ``NullBackend`` - no hardware / no library available. Reads nothing, outputs
   nothing, but lets the rest of the plugin run without crashing.

Every backend exposes the same tiny contract::

    backend.available -> bool
    backend.name      -> str
    backend.get_position() -> float | None   # -1.0 (full left) .. 1.0 (full right)
    backend.set_force(level: float)          # -1.0 .. 1.0, positive = push right
    backend.set_autocenter(level: float)     # 0.0 .. 1.0, hardware self-centering
    backend.close()

The plugin itself owns all of the "what force should we apply" logic, the
backends only translate a normalised force into hardware specific calls.
"""

from __future__ import annotations

import ctypes
import logging
import os
import platform


class BaseBackend:
    name = "base"
    available = False

    def get_position(self) -> float | None:
        return None

    def set_force(self, level: float) -> None: ...

    def set_autocenter(self, level: float) -> None: ...

    def close(self) -> None: ...


class NullBackend(BaseBackend):
    name = "none"
    available = True  # Always "available" as a last resort fallback.

    def get_position(self) -> float | None:
        return None


class LogitechBackend(BaseBackend):
    """Windows backend using the Logitech Steering Wheel SDK.

    The DLL is searched for next to the plugin and in a few common install
    locations. If it can not be found / initialised the backend reports itself
    as unavailable and the plugin falls back to the next option.
    """

    name = "logitech"

    # Common names shipped by the SDK (x64 build).
    _DLL_NAMES = [
        "LogitechSteeringWheelEnginesWrapper.dll",
        "LogitechSteeringWheel.dll",
    ]

    def __init__(self, device_index: int = 0):
        self.available = False
        self.device_index = device_index
        self._dll = None

        if platform.system() != "Windows":
            return

        dll = self._load_dll()
        if dll is None:
            return

        try:
            # LogiSteeringInitialize(bool ignoreXInputControllers)
            dll.LogiSteeringInitialize.restype = ctypes.c_bool
            if not dll.LogiSteeringInitialize(False):
                return

            dll.LogiUpdate()
            if not dll.LogiIsConnected(self.device_index):
                # Wheel SDK loaded but no wheel connected to this slot.
                logging.info(
                    "Logitech SDK loaded but no wheel on slot %s.", device_index
                )
                return

            self._dll = dll
            self.available = True
            logging.info("ForceFeedback: using Logitech SDK backend.")
        except Exception:
            logging.exception("Failed to initialise the Logitech SDK backend.")

    def _load_dll(self):
        here = os.path.dirname(__file__)
        search = [os.path.join(here, name) for name in self._DLL_NAMES]
        search += self._DLL_NAMES  # rely on PATH / working directory too
        for candidate in search:
            try:
                return ctypes.WinDLL(candidate)  # type: ignore[attr-defined]
            except Exception:
                continue
        logging.info("Logitech SDK DLL not found, skipping that backend.")
        return None

    def get_position(self) -> float | None:
        if not self.available or self._dll is None:
            return None
        try:
            self._dll.LogiUpdate()
            state = self._dll.LogiGetStateENGINES(self.device_index)
            if not state:
                return None
            # DIJOYSTATE2 - lX is the wheel axis in the range 0..65535.
            raw = ctypes.cast(state, ctypes.POINTER(ctypes.c_long))[0]
            return max(-1.0, min(1.0, (raw - 32767) / 32767))
        except Exception:
            return None

    def set_force(self, level: float) -> None:
        if not self.available or self._dll is None:
            return
        # The SDK constant force is an int percentage in [-100, 100].
        percent = int(max(-1.0, min(1.0, level)) * 100)
        try:
            self._dll.LogiPlayConstantForce(self.device_index, percent)
        except Exception:
            pass

    def set_autocenter(self, level: float) -> None:
        if not self.available or self._dll is None:
            return
        try:
            if level <= 0:
                self._dll.LogiStopSpringForce(self.device_index)
                return
            strength = int(max(0.0, min(1.0, level)) * 100)
            # offset 0 = center, saturation/coefficient control the spring shape.
            self._dll.LogiPlaySpringForce(self.device_index, 0, strength, strength)
        except Exception:
            pass

    def close(self) -> None:
        if self._dll is not None:
            try:
                self._dll.LogiStopConstantForce(self.device_index)
                self._dll.LogiStopSpringForce(self.device_index)
                self._dll.LogiSteeringShutdown()
            except Exception:
                pass
        self._dll = None
        self.available = False


class EvdevBackend(BaseBackend):
    """Linux backend using the kernel force feedback API via python-evdev."""

    name = "evdev"

    def __init__(self, device_path: str | None = None):
        self.available = False
        self._device = None
        self._effect_id = -1
        self._abs_info = None

        if platform.system() != "Linux":
            return

        try:
            import evdev
            from evdev import ecodes
        except Exception:
            logging.info("python-evdev not installed, skipping evdev backend.")
            return

        self._evdev = evdev
        self._ecodes = ecodes

        device = self._find_device(device_path)
        if device is None:
            return

        try:
            caps = device.capabilities()
            if ecodes.EV_FF not in caps:
                logging.info("Device %s has no force feedback support.", device.path)
                return

            # Remember the steering axis range so we can normalise readings.
            abs_caps = dict(caps.get(ecodes.EV_ABS, []))
            self._abs_info = abs_caps.get(ecodes.ABS_X)

            self._device = device
            self.available = True
            logging.info("ForceFeedback: using evdev backend on %s.", device.path)
        except Exception:
            logging.exception("Failed to initialise the evdev backend.")

    def _find_device(self, device_path: str | None):
        evdev = self._evdev
        ecodes = self._ecodes
        try:
            if device_path:
                return evdev.InputDevice(device_path)
            for path in evdev.list_devices():
                dev = evdev.InputDevice(path)
                caps = dev.capabilities()
                if ecodes.EV_FF in caps:
                    return dev
                dev.close()
        except Exception:
            logging.exception("Could not enumerate evdev devices.")
        logging.info("No force feedback capable evdev device found.")
        return None

    def get_position(self) -> float | None:
        if not self.available or self._device is None:
            return None
        try:
            value = self._device.absinfo(self._ecodes.ABS_X).value
            info = self._abs_info
            if info is None:
                return None
            span = (info.max - info.min) / 2 or 1
            center = (info.max + info.min) / 2
            return max(-1.0, min(1.0, (value - center) / span))
        except Exception:
            return None

    def set_force(self, level: float) -> None:
        if not self.available or self._device is None:
            return
        evdev = self._evdev
        ecodes = self._ecodes
        # FF_CONSTANT level is a signed 16 bit value. Positive = one direction.
        magnitude = int(max(-1.0, min(1.0, level)) * 32767)
        try:
            constant = evdev.ff.Constant(level=magnitude)
            effect_type = ecodes.FF_CONSTANT
            effect = evdev.ff.Effect(
                effect_type,
                self._effect_id,
                0,
                evdev.ff.Trigger(0, 0),
                # A few seconds of duration; we re-upload every frame so the
                # force stays fresh and continuous.
                evdev.ff.Replay(2000, 0),
                evdev.ff.EffectType(ff_constant_effect=constant),
            )
            # Re-uploading with the same id updates the running effect.
            self._effect_id = self._device.upload_effect(effect)
            self._device.write(ecodes.EV_FF, self._effect_id, 1)
        except Exception:
            pass

    def set_autocenter(self, level: float) -> None:
        if not self.available or self._device is None:
            return
        try:
            value = int(max(0.0, min(1.0, level)) * 0xFFFF)
            self._device.write(self._ecodes.EV_FF, self._ecodes.FF_AUTOCENTER, value)
        except Exception:
            pass

    def close(self) -> None:
        if self._device is not None:
            try:
                if self._effect_id != -1:
                    self._device.erase_effect(self._effect_id)
                self._device.close()
            except Exception:
                pass
        self._device = None
        self.available = False


def create_backend(preferred: str = "auto", device: str | None = None) -> BaseBackend:
    """Return the best usable backend.

    :param preferred: ``"auto"``, ``"logitech"``, ``"evdev"`` or ``"none"``.
    :param device: optional device path / index hint for the chosen backend.
    """
    builders = {
        "logitech": lambda: LogitechBackend(int(device) if device else 0),
        "evdev": lambda: EvdevBackend(device),
        "none": NullBackend,
    }

    if preferred in builders and preferred != "none":
        backend = builders[preferred]()
        if backend.available:
            return backend
        logging.warning(
            "Preferred FFB backend '%s' unavailable, using auto.", preferred
        )

    if preferred == "none":
        return NullBackend()

    for name in ("logitech", "evdev"):
        try:
            backend = builders[name]()
            if backend.available:
                return backend
        except Exception:
            logging.exception("Error while probing FFB backend '%s'.", name)

    return NullBackend()
