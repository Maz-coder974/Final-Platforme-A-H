from machine import Pin
from time import sleep_ms
b = Pin(6, Pin.IN, Pin.PULL_DOWN)
for _ in range(200):
    print(b.value())
    sleep_ms(100)
