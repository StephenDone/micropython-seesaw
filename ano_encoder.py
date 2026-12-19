# Adafruit ANO Rotary Navigation Encoder to I2C (seesaw, product 5740).
# One encoder (the ring, 20 steps a turn) and five buttons on seesaw pins:
# SELECT (centre) 1, UP 2, LEFT 3, DOWN 4, RIGHT 5. Default address 0x49.
from seesaw_i2c import Seesaw, INPUT_PULLUP

PRODUCT_ID = 5740
DEFAULT_ADDR = 0x49

SELECT, UP, LEFT, DOWN, RIGHT = 1, 2, 3, 4, 5
BUTTONS = (SELECT, UP, LEFT, DOWN, RIGHT)
NAMES = {SELECT: 'select', UP: 'up', LEFT: 'left', DOWN: 'down', RIGHT: 'right'}
_MASK = sum(1 << p for p in BUTTONS)


class AnoEncoder:
    def __init__(self, i2c, addr=DEFAULT_ADDR):
        self.ss = Seesaw(i2c, addr)
        if self.ss.product_id != PRODUCT_ID:
            raise OSError('0x%02x is product %d, not an ANO encoder' % (addr, self.ss.product_id))
        self.ss.pin_mode_bulk(_MASK, INPUT_PULLUP)
        self._offset = 0

    def position(self):
        return self.ss.encoder_position(0) + self._offset

    def set_position(self, pos):
        # This board's seesaw firmware ignores writes to the encoder position
        # register (checked on a 5740, date code 19095), so keep an offset.
        self._offset = pos - self.ss.encoder_position(0)

    def delta(self):
        """Change since the last delta() call."""
        return self.ss.encoder_delta(0)

    def buttons(self):
        """Dict of button -> True while pressed, keyed by SELECT, UP, LEFT, DOWN, RIGHT."""
        bits = self.ss.digital_read_bulk(_MASK)
        return {p: not (bits >> p) & 1 for p in BUTTONS}

    def pressed(self, button):
        return not (self.ss.digital_read_bulk(1 << button) >> button) & 1
