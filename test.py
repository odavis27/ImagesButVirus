import tkinter as tk

def open_custom_window(x, y, width, height, title="Window"):
    win = tk.Toplevel()
    win.overrideredirect(True)  # remove standard title bar
    win.geometry(f"{width}x{height}+{x}+{y}")

    # Frame for top bar (title + close button)
    top_bar = tk.Frame(win, bg="gray30", height=20)
    top_bar.pack(fill="x", side="top")

    # Title label (top-left)
    title_label = tk.Label(top_bar, text=title, bg="gray30", fg="white")
    title_label.pack(side="left", padx=5)

    # Close button (top-right)
    close_btn = tk.Button(top_bar, text="X", bg="red", fg="white", bd=0, command=win.destroy)
    close_btn.pack(side="right", padx=0)

    # Optional content area
    content = tk.Frame(win, bg="gray80")
    content.pack(fill="both", expand=True)

    # Example label inside content
    label = tk.Label(content, text=f"{title} content here")
    label.pack(expand=True)

    # Make window draggable
    def start_move(event):
        win.x = event.x
        win.y = event.y

    def do_move(event):
        dx = event.x - win.x
        dy = event.y - win.y
        geo = win.geometry()
        geo = geo.split('+')[0]
        width_height = geo.split('x')
        new_x = win.winfo_x() + dx
        new_y = win.winfo_y() + dy
        win.geometry(f"{width_height[0]}x{width_height[1]}+{new_x}+{new_y}")

    top_bar.bind("<Button-1>", start_move)
    top_bar.bind("<B1-Motion>", do_move)

    return win

# Usage
root = tk.Tk()
root.withdraw()

open_custom_window(100, 100, 30, 15, "First Window")
open_custom_window(450, 150, 200, 100, "Second Window")

root.mainloop()
