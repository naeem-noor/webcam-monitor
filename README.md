# Webcam Monitor

A small Python tool for Windows 10/11 that alerts you when an app uses your webcam.

## Features
- Popup alert when an app outside your trusted list uses the camera
- Logs network connections of desktop apps using the camera
- Checks at startup for common remote-access tools
- Saves a local log to `webcam_log.txt`

## Install and run
Requires Python 3.8 or newer.

    pip install -r requirements.txt
    python webcam_monitor.py

Press Ctrl+C to stop. Edit `TRUSTED` in the script to list the apps you trust.
 
## 🔁 Run automatically at sign-in
1. Run `python webcam_monitor.py` once to make sure it works.
2. Put the script in a permanent folder, such as `C:\SafetyTools`.
3. Rename `webcam_monitor.py` to `webcam_monitor.pyw` so no console window appears (turn on **File name extensions** in File Explorer).
4. Press `Win + R`, type `shell:startup` and press Enter.
5. Copy the `.pyw` file, then right-click in the Startup folder and choose **Paste shortcut** (on Windows 11, you may need **Show more options**).
6. Restart your PC.
 
To check it is running, look for `pythonw.exe` in **Task Manager → Details**. End that process to stop it (other Python tools use the same name), or delete the shortcut to disable auto-run.
Without a console, crashes are silent, so check `webcam_log.txt` now and then.
 
## Limitations
This tool shows warning signs only. It **cannot prove your webcam is safe**.
Advanced malware can bypass or erase the Windows records it reads, and a
network connection does not mean video is being sent. Use it alongside
up-to-date antivirus software. Provided without warranty.

## Contributing
Issues and pull requests are welcome.

## License
MIT
