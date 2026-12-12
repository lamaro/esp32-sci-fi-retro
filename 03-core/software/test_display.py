"""Test card for the Core's LCD: colour bars, a frame at the edges and text.

    python3 test_display.py [0|180] [MHz]
"""
import socket
import sys
import time

from PIL import Image, ImageDraw, ImageFont

from st7735 import ST7735

rotation = int(sys.argv[1]) if len(sys.argv) > 1 else 0
speed = int(float(sys.argv[2]) * 1e6) if len(sys.argv) > 2 else 32_000_000
img = Image.new("RGB", (128, 128), "black")
d = ImageDraw.Draw(img)
bars = ["#ff0000", "#00ff00", "#0000ff", "#ffffff", "#ffff00", "#00ffff", "#ff00ff", "#808080"]
for i, color in enumerate(bars):
    d.rectangle((i * 16, 80, i * 16 + 15, 111), fill=color)
d.rectangle((0, 0, 127, 127), outline="#34d399")       # must touch all four edges
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 22)
small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 10)
d.text((64, 24), "CORE", font=font, fill="#34d399", anchor="mm")
d.text((64, 50), socket.gethostname() + ".local", font=small, fill="white", anchor="mm")
d.text((64, 64), "pines arriba" if rotation == 0 else "girada 180", font=small, fill="#a6b2ac", anchor="mm")
d.text((4, 116), "R G B W Y C M", font=small, fill="#a6b2ac")

lcd = ST7735(rotation=rotation, speed_hz=speed)
lcd.show(img)
print(f"ok at {speed / 1e6:g} MHz: holding the image for 10 minutes (Ctrl+C to stop)")
try:
    time.sleep(600)     # the GPIO lines are released on exit, so stay alive
except KeyboardInterrupt:
    pass
lcd.close()
