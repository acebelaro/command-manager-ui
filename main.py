import time

from control.hw import KeyConrol

if __name__ == "__main__":
    print("Testing pydirectinput...")

    s = 3
    while s > 0:
        print(f"Clicking in {s} seconds...")
        s = s - 1
        time.sleep(1.0)

    while True:
        KeyConrol.key_press("d")
