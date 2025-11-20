import subprocess

def open_windows_terminal_with_title(title, command=""):
    """
    Opens a new Windows Command Prompt or PowerShell window with a specified title and executes a command.
    """
    # For Command Prompt:
    subprocess.Popen(f'start "{title}" cmd /k "{command}"', shell=True)
    # For PowerShell:
    # subprocess.Popen(f'start powershell -NoExit -Command "$host.UI.RawUI.WindowTitle = \'{title}\'; {command}"', shell=True)

# Example usage:
open_windows_terminal_with_title("Terminal_1", "dir")