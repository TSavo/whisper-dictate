import time
import keyboard


class Typer:
    def __init__(self):
        self._kb = None
        self._Key = None

    def _ensure_controller(self):
        if self._kb is None:
            from pynput.keyboard import Controller, Key
            self._kb = Controller()
            self._Key = Key

    def type_text(self, text):
        self._ensure_controller()
        Key = self._Key
        kb = self._kb
        self._wait_for_modifier_release()
        kb.release(Key.ctrl_l)
        kb.release(Key.ctrl_r)
        kb.release(Key.shift_l)
        kb.release(Key.shift_r)
        time.sleep(0.1)
        caps_on = False
        for char in text:
            if char.isupper():
                if not caps_on:
                    kb.press(Key.caps_lock)
                    kb.release(Key.caps_lock)
                    caps_on = True
                kb.type(char.lower())
            else:
                if caps_on:
                    kb.press(Key.caps_lock)
                    kb.release(Key.caps_lock)
                    caps_on = False
                kb.type(char)
        if caps_on:
            kb.press(Key.caps_lock)
            kb.release(Key.caps_lock)

    def _wait_for_modifier_release(self):
        while keyboard.is_pressed("ctrl") or keyboard.is_pressed("shift"):
            time.sleep(0.02)
