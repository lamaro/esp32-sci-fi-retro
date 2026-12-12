"""Status screen for the Core's LCD: the clock, each ESP32 board and the Pi itself.

The boards' state comes from the panel's history (scripts/collector.mjs in the
panel repo writes one row per board every minute), so this never talks to the
boards directly. Runs as the systemd service "core-display".

    python3 core_status.py
"""
import os
import signal
import socket
import sqlite3
import time
import unicodedata
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

from st7735 import ST7735

DB = os.environ.get("HISTORY_DB", "/home/lean/panel-data/history.db")
ENV_FILE = os.environ.get("PANEL_ENV", "/home/lean/panel/.env.local")
REFRESH_S = 5
STALE_S = 150          # a row older than this means the collector stopped

INK = "#0a0e0d"
LINE = "#1f2a26"
TEXT = "#f4f7f5"
DIM = "#7d8983"
ACCENT = "#34d399"
WARN = "#fbbf24"
DANGER = "#f43f5e"

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
mono = ImageFont.truetype(FONT_DIR + "DejaVuSansMono.ttf", 10)
mono_b = ImageFont.truetype(FONT_DIR + "DejaVuSansMono-Bold.ttf", 11)
clock_f = ImageFont.truetype(FONT_DIR + "DejaVuSansMono-Bold.ttf", 22)


def slug(name):
    """Same board id as the panel and the collector."""
    plain = "".join(c for c in unicodedata.normalize("NFD", name) if unicodedata.category(c) != "Mn").lower()
    out = "".join(c if c.isalnum() else "-" for c in plain)
    while "--" in out:
        out = out.replace("--", "-")
    return out.strip("-") or "placa"


def boards():
    """[(id, name)] from ESP32_DEVICES in the panel's .env.local."""
    raw = os.environ.get("ESP32_DEVICES", "")
    if not raw and os.path.exists(ENV_FILE):
        for line in open(ENV_FILE, encoding="utf-8"):
            if line.startswith("ESP32_DEVICES="):
                raw = line.split("=", 1)[1].strip().strip('"')
    result = []
    for entry in filter(None, (e.strip() for e in raw.split(","))):
        name = entry.split("=", 1)[0].strip() if "=" in entry else entry
        result.append((slug(name), name))
    return result


def latest(device):
    """(ts, online, rssi) of the board's last sample, or None."""
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=2)
        row = con.execute("SELECT ts, online, rssi FROM samples WHERE device = ? ORDER BY ts DESC LIMIT 1", (device,)).fetchone()
        con.close()
        return row
    except sqlite3.Error:
        return None


def cpu_temp():
    try:
        return int(open("/sys/class/thermal/thermal_zone0/temp").read()) / 1000
    except OSError:
        return None


def wifi_dbm():
    try:
        for line in open("/proc/net/wireless"):
            if line.strip().startswith("wlan0:"):
                return int(float(line.split()[3]))
    except (OSError, ValueError, IndexError):
        pass
    return None


def local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.168.0.1", 9))      # no packet is sent; picks the LAN address
            return s.getsockname()[0]
    except OSError:
        return "sin red"


def signal_color(dbm):
    if dbm is None:
        return DIM
    return ACCENT if dbm >= -67 else WARN if dbm >= -75 else DANGER


def bars(d, x, y, dbm):
    """Four signal bars, like the console's status scene."""
    n = 0 if dbm is None else 4 if dbm >= -60 else 3 if dbm >= -67 else 2 if dbm >= -75 else 1
    for i in range(4):
        h = 3 + i * 2
        d.rectangle((x + i * 4, y + 9 - h, x + i * 4 + 2, y + 9), fill=signal_color(dbm) if i < n else LINE)


def draw(board_list):
    img = Image.new("RGB", (128, 128), INK)
    d = ImageDraw.Draw(img)
    now = datetime.now()

    # Title bar
    d.rectangle((0, 0, 127, 13), fill=ACCENT)
    d.text((4, 1), "CORE", font=mono_b, fill=INK)
    d.text((124, 1), now.strftime("%d/%m"), font=mono_b, fill=INK, anchor="ra")

    # Clock
    d.text((64, 30), now.strftime("%H:%M"), font=clock_f, fill=TEXT, anchor="mm")
    d.line((4, 45, 123, 45), fill=LINE)

    # Boards
    y = 50
    for device, name in board_list[:3]:
        row = latest(device)
        fresh = row is not None and time.time() - row[0] < STALE_S
        up = fresh and row[1] == 1
        rssi = row[2] if up else None
        d.ellipse((4, y + 3, 9, y + 8), fill=ACCENT if up else DANGER if fresh else DIM)
        d.text((14, y), name[:10], font=mono, fill=TEXT if up else DIM)
        if up:
            bars(d, 108, y, rssi)
            d.text((104, y), f"{rssi}", font=mono, fill=DIM, anchor="ra")
        else:
            d.text((123, y), "off" if fresh else "?", font=mono, fill=DIM, anchor="ra")
        y += 14
    d.line((4, y + 1, 123, y + 1), fill=LINE)

    # The Pi itself
    temp, dbm = cpu_temp(), wifi_dbm()
    d.text((4, 99), local_ip(), font=mono, fill=DIM)
    temp_txt = f"{temp:.0f}°C" if temp is not None else "--"
    d.text((4, 113), temp_txt, font=mono, fill=WARN if temp and temp >= 70 else TEXT)
    if dbm is not None:
        d.text((104, 113), f"{dbm}", font=mono, fill=DIM, anchor="ra")
        bars(d, 108, 113, dbm)
    return img


def main():
    lcd = ST7735(rotation=0, speed_hz=16_000_000)
    running = True

    def stop(*_):
        nonlocal running
        running = False

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    board_list = boards()
    while running:
        lcd.show(draw(board_list))
        for _ in range(REFRESH_S * 10):
            if not running:
                break
            time.sleep(0.1)
    lcd.show(Image.new("RGB", (128, 128), "black"))
    lcd.backlight(False)
    lcd.close()


if __name__ == "__main__":
    main()
