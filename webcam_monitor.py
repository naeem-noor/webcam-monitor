"""Webcam monitor for Windows 10/11.

Install:  pip install psutil
Run:      python webcam_monitor.py      (Ctrl+C to stop)

Reads the camera usage records Windows keeps, alerts when an app starts using
the webcam, and shows that app's network connections.
"""
import ctypes
import threading
import time
import winreg
from datetime import datetime, timedelta, timezone

import psutil

BASE = r"Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\webcam"
LOG_FILE = "webcam_log.txt"
# Apps you trust to use the camera (lowercase, part of the name is enough)
TRUSTED = ["zoom.exe", "ms-teams.exe", "windowscamera"]
# Legitimate remote-control tools that attackers and scammers also abuse
REMOTE_TOOLS = ["anydesk", "teamviewer", "rustdesk", "ultraviewer", "vnc",
                "screenconnect", "ammyy", "remoteutilities", "splashtop"]


def log(message):
    line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {message}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def popup(message):
    # Runs in a thread so monitoring continues while the box is open
    threading.Thread(
        target=ctypes.windll.user32.MessageBoxW,
        args=(0, message, "Webcam alert", 0x30 | 0x40000),
        daemon=True,
    ).start()


def filetime(value):
    start = datetime(1601, 1, 1, tzinfo=timezone.utc)
    return (start + timedelta(microseconds=value // 10)).astimezone()


def read_records(hive, path=BASE):
    """Yield (app, last_start, last_stop) for every app in the camera records."""
    access = winreg.KEY_READ | winreg.KEY_WOW64_64KEY
    try:
        key = winreg.OpenKey(hive, path, 0, access)
    except OSError:
        return
    with key:
        subkeys, values, _ = winreg.QueryInfoKey(key)
        data = {}
        for i in range(values):
            name, value, _ = winreg.EnumValue(key, i)
            data[name] = value
        if "LastUsedTimeStart" in data:
            app = path.rsplit("\\", 1)[-1].replace("#", "\\")
            yield app, data["LastUsedTimeStart"], data.get("LastUsedTimeStop", 0)
        for i in range(subkeys):
            yield from read_records(hive, path + "\\" + winreg.EnumKey(key, i))


def connections_for(app):
    """Network connections of a desktop app, matched by its .exe path."""
    if "\\" not in app:
        return ["(Store app: check it in Resource Monitor > Network)"]
    found = []
    for proc in psutil.process_iter(["exe"]):
        if (proc.info["exe"] or "").lower() != app.lower():
            continue
        try:
            get = getattr(proc, "net_connections", None) or proc.connections
            for c in get(kind="inet"):
                if c.raddr:
                    found.append(f"{c.raddr.ip}:{c.raddr.port} ({c.status})")
        except psutil.AccessDenied:
            found.append("(access denied: run as Administrator)")
        except psutil.NoSuchProcess:
            pass
    return found


def check_remote_tools():
    names = {(p.info["name"] or "").lower() for p in psutil.process_iter(["name"])}
    hits = sorted(n for n in names if any(t in n for t in REMOTE_TOOLS))
    if hits:
        log("Remote-access tools running: " + ", ".join(hits))
    else:
        log("No known remote-access tools running.")


def main():
    log("Webcam monitor started.")
    check_remote_tools()
    seen = {}  # (hive, app) -> (start, stop)
    first_pass = True
    while True:
        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            for app, start, stop in read_records(hive):
                old = seen.get((hive, app))
                seen[(hive, app)] = (start, stop)
                active = start != 0 and stop == 0
                new_use = old is None or old[0] != start
                trusted = any(t in app.lower() for t in TRUSTED)
                label = "trusted" if trusted else "NOT IN TRUSTED LIST"

                if first_pass and not active:
                    if start:
                        log(f"History: {app} last used camera {filetime(start):%d %b %H:%M}")
                elif new_use and start:
                    state = "IS USING" if active else "briefly used"
                    log(f"{app} {state} the camera ({label})")
                    for conn in connections_for(app):
                        log(f"    connected to {conn}")
                    if not trusted:
                        popup(f"{app}\n{state} your camera.")
                elif old and old[1] == 0 and stop:
                    log(f"{app} stopped using the camera")
        first_pass = False
        time.sleep(2)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("Monitor stopped.")
