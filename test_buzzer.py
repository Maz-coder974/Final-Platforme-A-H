from machine import Pin
from time import sleep_ms
b = Pin(9, Pin.OUT, value=0)
try:
    for _ in range(3):
        b.on(); sleep_ms(250); b.off(); sleep_ms(250)
finally:
    b.off()
