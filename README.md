# micropython-seesaw

Small MicroPython drivers for Adafruit boards built on the seesaw chip, over I2C. They are plain Python, with no dependencies beyond `machine.I2C`.

| File | Board | Default address |
|---|---|---|
| `seesaw_i2c.py` | The seesaw protocol: GPIO, encoders, NeoPixels. Every driver below uses it. | - |
| `neokey1x4.py` | NeoKey 1x4 (product 4980): 4 keys, 4 NeoPixels | 0x30 |
| `neorotary4.py` | NeoRotary 4 / I2C Quad Rotary Encoder (product 5752): 4 encoders with push switches, 4 NeoPixels | 0x49 |
| `ano_encoder.py` | ANO Rotary Navigation Encoder to I2C (product 5740): a ring encoder and 5 buttons | 0x49 |
| `rotary_encoder.py` | I2C Stemma QT Rotary Encoder (product 4991): 1 encoder with a push switch, 1 NeoPixel | 0x36 |

Each driver checks the board's product ID and raises `OSError` if the address holds a different board.

## Installing

With `mpremote`, install one driver (it brings `seesaw_i2c.py` with it) or all of them into the board's `/lib`:

```
mpremote mip install github:StephenDone/micropython-seesaw/ano_encoder.json
mpremote mip install github:StephenDone/micropython-seesaw
```

Add `@v1.0.0` (or another tag) to the URL to install a fixed version instead of the latest. Or copy the `.py` files to the board's `/lib` by hand.

To use the drivers in a project's repository, add this repository as a git submodule, for example as the project's `lib` folder.

## Example

```python
from machine import I2C, Pin
from ano_encoder import AnoEncoder, SELECT

i2c = I2C(0, scl=Pin(5), sda=Pin(4), freq=100_000)
ano = AnoEncoder(i2c)
print(ano.position(), ano.pressed(SELECT))
```

## Notes

- The ANO board's seesaw firmware ignores writes to the encoder position register (checked on a board with date code 19095), so `AnoEncoder.set_position()` keeps an offset in the driver instead. The 4991 rotary encoder accepts the write.
- Tested on a Raspberry Pi Pico Plus 2 W and on an ESP32-P4 (Guition JC4880P443C), at 100 kHz.
- The register map follows Adafruit's [CircuitPython seesaw library](https://github.com/adafruit/Adafruit_CircuitPython_seesaw).
