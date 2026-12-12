from machine import Pin, I2C
from ssd1306 import SSD1306_I2C
from time import sleep_ms
i2c = I2C(0, sda=Pin(11), scl=Pin(12), freq=100000)
a = i2c.scan()
addr = 0x3C if 0x3C in a else 0x3D
if addr not in a:
    raise OSError("OLED non detecte")
oled = SSD1306_I2C(128, 32, i2c, addr)
oled.fill(1); oled.show(); sleep_ms(500)
oled.fill(0)
oled.text("OLED OK", 0, 0)
oled.text("NANO ESP32", 0, 16)
oled.show()
