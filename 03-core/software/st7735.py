"""ST7735S 1.44" 128x128 LCD on the Raspberry Pi's SPI0 (same screen as the console).

Wiring (03-core/README.md): CS -> CE0 (pin 24), A0/DC -> GPIO 24 (pin 18),
RESET -> GPIO 25 (pin 22), LED/BL -> GPIO 18 (pin 12), SDA -> MOSI, SCK -> SCLK.
The init sequence and memory offsets are the console firmware's (display_ui.py).
"""
import time

import lgpio
import spidev

WIDTH = HEIGHT = 128
DC, RST, BL = 24, 25, 18

# 0x08 = pins on top, offsets 2/1. 0xC8 = turned 180 deg (pins at the bottom), offsets 2/3.
ROTATIONS = {0: (0x08, 2, 1), 180: (0xC8, 2, 3)}


class ST7735:
    def __init__(self, rotation=0, speed_hz=32_000_000, dc=DC, rst=RST, mode=0):
        self.madctl, self.x_off, self.y_off = ROTATIONS[rotation]
        self.dc, self.rst = dc, rst
        self.chip = lgpio.gpiochip_open(0)
        for pin in (dc, rst, BL):
            lgpio.gpio_claim_output(self.chip, pin, 0)
        self.spi = spidev.SpiDev()
        self.spi.open(0, 0)
        self.spi.max_speed_hz = speed_hz
        self.spi.mode = mode
        self._init()
        self.backlight(True)

    def command(self, cmd, data=b""):
        lgpio.gpio_write(self.chip, self.dc, 0)
        self.spi.writebytes([cmd])
        if data:
            lgpio.gpio_write(self.chip, self.dc, 1)
            self.spi.writebytes2(data)

    def _init(self):
        lgpio.gpio_write(self.chip, self.rst, 1); time.sleep(0.05)
        lgpio.gpio_write(self.chip, self.rst, 0); time.sleep(0.05)
        lgpio.gpio_write(self.chip, self.rst, 1); time.sleep(0.12)
        c = self.command
        c(0x01); time.sleep(0.15)
        c(0x11); time.sleep(0.12)
        c(0xB1, bytes((1, 44, 45)))
        c(0xB2, bytes((1, 44, 45)))
        c(0xB3, bytes((1, 44, 45, 1, 44, 45)))
        c(0xB4, bytes((7,)))
        c(0xC0, bytes((0xA2, 2, 0x84)))
        c(0xC1, bytes((0xC5,)))
        c(0xC2, bytes((10, 0)))
        c(0xC3, bytes((0x8A, 0x2A)))
        c(0xC4, bytes((0x8A, 0xEE)))
        c(0xC5, bytes((14,)))
        c(0x20)
        c(0x36, bytes((self.madctl,)))
        c(0x3A, bytes((5,)))
        c(0xE0, bytes((15, 26, 15, 24, 47, 40, 32, 34, 31, 27, 35, 55, 0, 7, 2, 16)))
        c(0xE1, bytes((15, 27, 15, 23, 51, 44, 41, 46, 48, 48, 57, 63, 0, 7, 3, 16)))
        c(0x13); time.sleep(0.01)
        c(0x29); time.sleep(0.1)

    def backlight(self, on):
        lgpio.gpio_write(self.chip, BL, 1 if on else 0)

    def show(self, image):
        """Send a 128x128 PIL image."""
        rgb = image.convert("RGB").resize((WIDTH, HEIGHT)).tobytes()
        buf = bytearray(WIDTH * HEIGHT * 2)
        for i in range(WIDTH * HEIGHT):
            r, g, b = rgb[3 * i], rgb[3 * i + 1], rgb[3 * i + 2]
            v = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
            buf[2 * i] = v >> 8
            buf[2 * i + 1] = v & 0xFF
        x0, y0 = self.x_off, self.y_off
        self.command(0x2A, bytes((0, x0, 0, x0 + WIDTH - 1)))
        self.command(0x2B, bytes((0, y0, 0, y0 + HEIGHT - 1)))
        self.command(0x2C, bytes(buf))

    def close(self):
        self.spi.close()
        lgpio.gpiochip_close(self.chip)
