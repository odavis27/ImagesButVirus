import tkinter as tk
import ctypes

# Win32 constants
GWL_STYLE = -16
WS_MINIMIZEBOX = 0x00020000
WS_MAXIMIZEBOX = 0x00010000

root = tk.Tk()
root.withdraw()  # hide the root window

import tkinter as tk
import ctypes

GWL_STYLE    = -16
WS_MINIMIZEBOX = 0x00020000
WS_MAXIMIZEBOX = 0x00010000

import tkinter as tk

root = tk.Tk()
root.withdraw()  # hide main window

def open_window(x, y, width, height, title="Window", borderless=True):
    win = tk.Toplevel()
    win.geometry(f"{width}x{height}+{x}+{y}")

    if borderless:
        # Removes title bar and window frame entirely
        win.overrideredirect(True)
    else:
        win.title(title)

    # Optional: add a label
    label = tk.Label(win, text="", bg="gray80", fg="black")
    label2 = tk.Label(win, text=title, bg="white", fg="black",pady=0, padx=0)
    label2.pack()
    label.pack(expand=True, fill="both")

    square = tk.Frame(win, width=20, height=20, bg="red")
    square.place(relx=1.0, y=0, anchor="ne")     # <--- pinned to top-right
    label = tk.Label(square, text="X", bg="red", fg="white")
    label.pack(expand=True)  # center the text
    win.update()
    return win


def init_windows(wind_count):
    for i in range(wind_count):
        open_window(350, 150, 150, 80, f"window_{i}")

if __name__ == "__main__":
    #open_window(1, "Small Window 1")
    #open_window(350, 150, 150, 80, "Small Window 2")
    #root.mainloop()
    #init_windows(1)
    open_window(350, 150, 150, 80, f"window_{2}")
    while True:
        pass