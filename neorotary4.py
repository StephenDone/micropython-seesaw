# Adafruit NeoRotary 4 / I2C Quad Rotary Encoder (product 5752).
# Encoders 0-3, push switches on seesaw pins 12, 14, 17, 9, 4 NeoPixels on pin 18.
from seesaw_i2c import Seesaw, SeesawPixels, INPUT_PULLUP

PRODUCT_ID = 5752
DEFAULT_ADDR = 0x49
_SWITCH_PINS = (12, 14, 17, 9)
_SWITCH_MASK = sum(1 << p for p in _SWITCH_PINS)


class NeoRotary4:
    def __init__(self, i2c, addr=DEFAULT_ADDR, brightness=0.2):
        self.ss = Seesaw(i2c, addr)
        if self.ss.product_id != PRODUCT_ID:
            raise OSError('0x%02x is product %d, not a NeoRotary 4' % (addr, self.ss.product_id))
        self.ss.pin_mode_bulk(_SWITCH_MASK, INPUT_PULLUP)
        self.pixels = SeesawPixels(self.ss, 18, 4, brightness=brightness)

    def position(self, n):
        return self.ss.encoder_position(n)

    def positions(self):
        return tuple(self.ss.encoder_position(n) for n in range(4))

    def delta(self, n):
        """Change since the last delta() call for that encoder."""
        return self.ss.encoder_delta(n)

    def set_position(self, n, pos):
        self.ss.set_encoder_position(pos, n)

    def switches(self):
        """Tuple of 4 bools, True while a knob is pressed in."""
        bits = self.ss.digital_read_bulk(_SWITCH_MASK)
        return tuple(not (bits >> p) & 1 for p in _SWITCH_PINS)
