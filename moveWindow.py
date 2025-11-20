import pyautogui
import time
import subprocess
#import initVideo
#window_count = 10
#initVideo.init_windows(window_count)
##print('e')
#print(pyautogui.getWindowsWithTitle("tk"))


def move_external_window(window_index, x, y, width, height):
    # Example: Launch Notepad and then move its window
    #subprocess.Popen(["notepad.exe"])
    #time.sleep(1) # Give the application time to start
    try:
        windows = pyautogui.getWindowsWithTitle("tk")
        window = windows[window_index]
        if window:
            
            window.moveTo(x, y)
            window.resizeTo(width, height)
            #print(f"Moved '{window_title}' to ({x}, {y})")
        else:
            print(f"Window '{window_index}' not found.")
    except Exception as e:
        print(window_index)
        print(f"Error moving window: {e}")

if __name__ == "__main__":
    move_external_window("Terminal_1", 500, 1, 1, 1) 