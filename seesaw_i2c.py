# Minimal MicroPython driver for Adafruit seesaw I2C devices.
# Register map follows Adafruit_CircuitPython_seesaw.
import struct
import time

_STATUS = 0x00
_STATUS_HW_ID = 0x01
_STATUS_VERSION = 0x02
_STATUS_SWRST = 0x7F

_GPIO = 0x01
_GPIO_DIRSET = 0x02
_GPIO_DIRCLR = 0x03
_GPIO_BULK = 0x04
_GPIO_SET = 0x05
_GPIO_CLR = 0x06
_GPIO_PULLENSET = 0x0B
_GPIO_PULLENCLR = 0x0C

_NEOPIXEL = 0x0E
_NEOPIXEL_PIN = 0x01
_NEOPIXEL_BUF_LENGTH = 0x03
_NEOPIXEL_BUF = 0x04
_NEOPIXEL_SHOW = 0x05

_ENCODER = 0x11
_ENCODER_POSITION = 0x30
_ENCODER_DELTA = 0x40

INPUT = 0
OUTPUT = 1
INPUT_PULLUP = 2

_KNOWN_HW_IDS = (0x55, 0x84, 0x85, 0x87, 0x88, 0x89, 0x8A, 0x8B, 0x8C)


class Seesaw:
    def __init__(self, i2c, addr, reset=True, read_delay_us=1000):
        self.i2c = i2c
        self.addr = addr
        self.read_delay_us = read_delay_us
        if reset:
            self.sw_reset()
        self.hw_id = self.read8(_STATUS, _STATUS_HW_ID)
        if self.hw_id not in _KNOWN_HW_IDS:
            raise OSError('seesaw at 0x%02x returned hw id 0x%02x' % (addr, self.hw_id))
        self.product_id = self.version() >> 16

    # --- raw register access ---
    def write(self, base, reg, data=b''):
        self.i2c.writeto(self.addr, bytes((base, reg)) + data)

    def read(self, base, reg, n, delay_us=None):
        self.i2c.writeto(self.addr, bytes((base, reg)))
        time.sleep_us(self.read_delay_us if delay_us is None else delay_us)
        return self.i2c.readfrom(self.addr, n)

    def read8(self, base, reg):
        return self.read(base, reg, 1)[0]

    def sw_reset(self):
        self.write(_STATUS, _STATUS_SWRST, b'\xff')
        time.sleep_ms(50)

    def version(self):
        return struct.unpack('>I', self.read(_STATUS, _STATUS_VERSION, 4))[0]

    # --- GPIO ---
    def pin_mode_bulk(self, mask, mode):
        m = struct.pack('>I', mask)
        if mode == OUTPUT:
            self.write(_GPIO, _GPIO_DIRSET, m)
        else:
            self.write(_GPIO, _GPIO_DIRCLR, m)
            if mode == INPUT_PULLUP:
                self.write(_GPIO, _GPIO_PULLENSET, m)
                self.write(_GPIO, _GPIO_SET, m)
            else:
                self.write(_GPIO, _GPIO_PULLENCLR, m)

    def digital_write_bulk(self, mask, value):
        self.write(_GPIO, _GPIO_SET if value else _GPIO_CLR, struct.pack('>I', mask))

    def digital_read_bulk(self, mask=0xFFFFFFFF):
        buf = bytearray(self.read(_GPIO, _GPIO_BULK, 4))
        buf[0] &= 0x3F
        return struct.unpack('>I', buf)[0] & mask

    # --- encoders ---
    def encoder_position(self, n=0):
        return struct.unpack('>i', self.read(_ENCODER, _ENCODER_POSITION + n, 4))[0]

    def set_encoder_position(self, pos, n=0):
        self.write(_ENCODER, _ENCODER_POSITION + n, struct.pack('>i', pos))

    def encoder_delta(self, n=0):
        return struct.unpack('>i', self.read(_ENCODER, _ENCODER_DELTA + n, 4))[0]


class SeesawPixels:
    """NeoPixels driven by a seesaw chip. Colours are (r, g, b) tuples or 0xRRGGBB ints."""

    def __init__(self, ss, pin, n, brightness=0.2, order='GRB', auto_write=True):
        self.ss = ss
        self.n = n
        self.brightness = brightness
        self.auto_write = auto_write
        self._idx = tuple('RGB'.index(c) for c in order)
        self._colors = [(0, 0, 0)] * n
        self._buf = bytearray(n * 3)
        ss.write(_NEOPIXEL, _NEOPIXEL_PIN, bytes((pin,)))
        ss.write(_NEOPIXEL, _NEOPIXEL_BUF_LENGTH, struct.pack('>H', n * 3))

    def __len__(self):
        return self.n

    def __getitem__(self, i):
        return self._colors[i]

    def __setitem__(self, i, color):
        if isinstance(color, int):
            color = ((color >> 16) & 0xFF, (color >> 8) & 0xFF, color & 0xFF)
        self._colors[i] = color
        if self.auto_write:
            self.show()

    def fill(self, color):
        aw = self.auto_write
        self.auto_write = False
        for i in range(self.n):
            self[i] = color
        self.auto_write = aw
        if aw:
            self.show()

    def show(self):
        b = self.brightness
        buf = self._buf
        for i, c in enumerate(self._colors):
            for j, k in enumerate(self._idx):
                buf[i * 3 + j] = int(c[k] * b)
        step = 22  # seesaw accepts 2 offset bytes + up to 22 data bytes per write
        for off in range(0, len(buf), step):
            self.ss.write(_NEOPIXEL, _NEOPIXEL_BUF, struct.pack('>H', off) + buf[off:off + step])
        self.ss.write(_NEOPIXEL, _NEOPIXEL_SHOW)


def colorwheel(pos):
    """0-255 -> (r, g, b) around the colour wheel."""
    pos &= 0xFF
    if pos < 85:
        return (255 - pos * 3, pos * 3, 0)
    if pos < 170:
        pos -= 85
        return (0, 255 - pos * 3, pos * 3)
    pos -= 170
    return (pos * 3, 0, 255 - pos * 3)
