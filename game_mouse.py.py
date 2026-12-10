"""
game_mouse.py - hotkey-driven mouse macros that work inside games (Windows).

Setup:
    pip install pydirectinput pynput

Run:
    python game_mouse.py
    (If the game ignores the input, run your terminal as Administrator.)

Hotkeys (they work while the game is the focused window):
    F6  - toggle auto-clicker on/off
    F7  - play SEQUENCE once
    F10 - quit the script

Emergency stop: slam your mouse into the top-left corner of the screen.
"""

import threading
import time

import pydirectinput
from pynput import keyboard

# ---------------- settings you can change ----------------
CLICK_INTERVAL = 0.10   # seconds between auto-clicks (0.10 = 10 clicks/sec)
CLICK_BUTTON = "left"   # "left", "right", or "middle"

# What F7 does, top to bottom. Available actions:
#   ("move_rel", dx, dy)  move the mouse by dx, dy pixels from where it is
#   ("move_to", x, y)     move the mouse to an exact screen position
#   ("click", button)     click "left" / "right" / "middle"
#   ("hold", button, sec) hold a button down for sec seconds
#   ("wait", sec)         pause
SEQUENCE = [
    ("move_rel", 100, 0),
    ("click", "left"),
    ("wait", 0.2),
    ("move_rel", -100, 0),
    ("click", "right"),
]

TOGGLE_KEY = keyboard.Key.f6
SEQUENCE_KEY = keyboard.Key.f7
QUIT_KEY = keyboard.Key.f10
# ----------------------------------------------------------

pydirectinput.PAUSE = 0        # no built-in delay after each action
pydirectinput.FAILSAFE = True  # top-left corner aborts

clicking = threading.Event()
stop = threading.Event()
sequence_lock = threading.Lock()


def autoclick_loop():
    while not stop.is_set():
        if clicking.is_set():
            pydirectinput.click(button=CLICK_BUTTON)
            time.sleep(CLICK_INTERVAL)
        else:
            time.sleep(0.01)


def play_sequence():
    # Ignore F7 presses while a sequence is already running
    if not sequence_lock.acquire(blocking=False):
        return
    try:
        for action, *args in SEQUENCE:
            if stop.is_set():
                break
            if action == "move_rel":
                # relative=True makes it work in games that use raw mouse input
                pydirectinput.moveRel(args[0], args[1], relative=True)
            elif action == "move_to":
                pydirectinput.moveTo(args[0], args[1])
            elif action == "click":
                pydirectinput.click(button=args[0])
            elif action == "hold":
                pydirectinput.mouseDown(button=args[0])
                time.sleep(args[1])
                pydirectinput.mouseUp(button=args[0])
            elif action == "wait":
                time.sleep(args[0])
            else:
                print(f"Unknown action: {action}")
    finally:
        sequence_lock.release()


def on_press(key):
    if key == TOGGLE_KEY:
        if clicking.is_set():
            clicking.clear()
            print("Auto-clicker OFF")
        else:
            clicking.set()
            print("Auto-clicker ON")
    elif key == SEQUENCE_KEY:
        threading.Thread(target=play_sequence, daemon=True).start()
    elif key == QUIT_KEY:
        print("Quitting.")
        stop.set()
        return False  # stops the listener


if __name__ == "__main__":
    print(__doc__)
    threading.Thread(target=autoclick_loop, daemon=True).start()
    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()