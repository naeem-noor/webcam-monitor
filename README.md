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

## Limitations
This tool shows warning signs only. It **cannot prove your webcam is safe**.
Advanced malware can bypass or erase the Windows records it reads, and a
network connection does not mean video is being sent. Use it alongside
up-to-date antivirus software. Provided without warranty.

## Contributing
Issues and pull requests are welcome.

## License
MIT
