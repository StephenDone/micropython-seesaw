# Adafruit NeoKey 1x4 (product 4980): 4 keys on seesaw pins 4-7, 4 NeoPixels on pin 3.
from seesaw_i2c import Seesaw, SeesawPixels, INPUT_PULLUP

PRODUCT_ID = 4980
DEFAULT_ADDR = 0x30
_KEY_MASK = 0xF0


class NeoKey1x4:
    def __init__(self, i2c, addr=DEFAULT_ADDR, brightness=0.2):
        self.ss = Seesaw(i2c, addr)
        if self.ss.product_id != PRODUCT_ID:
            raise OSError('0x%02x is product %d, not a NeoKey 1x4' % (addr, self.ss.product_id))
        self.ss.pin_mode_bulk(_KEY_MASK, INPUT_PULLUP)
        self.pixels = SeesawPixels(self.ss, 3, 4, brightness=brightness)

    def keys(self):
        """Tuple of 4 bools, True while a key is held down."""
        bits = self.ss.digital_read_bulk(_KEY_MASK)
        return tuple(not (bits >> (4 + i)) & 1 for i in range(4))

    def __getitem__(self, i):
        return self.keys()[i]
