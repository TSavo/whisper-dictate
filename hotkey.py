"""Hotkey detection using the keyboard library.

Tracks Ctrl and Shift key state and fires callbacks when the
combination is pressed/released.
"""

import keyboard


class HotkeyListener:
    """Listens for Ctrl+Shift press/release and calls provided callbacks.

    Hooks into all keyboard events via the keyboard library. Tracks
    modifier state to detect the combo without requiring a terminal key.
    """
    def __init__(self, on_press, on_release):
        self._on_press = on_press
        self._on_release = on_release
        self._ctrl_down = False
        self._shift_down = False
        self._active = False

    def start(self):
        keyboard.hook(self._on_key_event)

    def stop(self):
        keyboard.unhook_all()

    def _on_key_event(self, event):
        is_down = event.event_type == "down"
        name = event.name
        if name in ("ctrl", "left ctrl", "right ctrl"):
            self._ctrl_down = is_down
        elif name in ("shift", "left shift", "right shift"):
            self._shift_down = is_down
        else:
            return
        both = self._ctrl_down and self._shift_down
        if both and not self._active:
            self._active = True
            self._on_press()
        elif not both and self._active:
            self._active = False
            self._on_release()
