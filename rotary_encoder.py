# Adafruit I2C Stemma QT Rotary Encoder breakout with NeoPixel (seesaw,
# product 4991). One encoder, its push switch on seesaw pin 24 and one
# NeoPixel on seesaw pin 6. Default address 0x36 (0x36 to 0x3D with the
# address jumpers).
from seesaw_i2c import Seesaw, SeesawPixels, INPUT_PULLUP

PRODUCT_ID = 4991
DEFAULT_ADDR = 0x36
_SWITCH_PIN = 24


class RotaryEncoder:
    def __init__(self, i2c, addr=DEFAULT_ADDR, brightness=0.2):
        self.ss = Seesaw(i2c, addr)
        if self.ss.product_id != PRODUCT_ID:
            raise OSError('0x%02x is product %d, not a rotary encoder breakout' % (addr, self.ss.product_id))
        self.ss.pin_mode_bulk(1 << _SWITCH_PIN, INPUT_PULLUP)
        self.pixels = SeesawPixels(self.ss, 6, 1, brightness=brightness)

    def position(self):
        return self.ss.encoder_position(0)

    def set_position(self, pos):
        self.ss.set_encoder_position(pos, 0)

    def delta(self):
        """Change since the last delta() call."""
        return self.ss.encoder_delta(0)

    def pressed(self):
        """True while the knob is pressed in."""
        return not (self.ss.digital_read_bulk(1 << _SWITCH_PIN) >> _SWITCH_PIN) & 1

    def color(self, c):
        """Set the NeoPixel: (r, g, b) or 0xRRGGBB; 0 turns it off."""
        self.pixels[0] = c
