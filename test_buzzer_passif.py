from machine import Pin, PWM
from time import sleep_ms
p = PWM(Pin(9), freq=2000, duty_u16=32768)
try:
    sleep_ms(300)
finally:
    p.duty_u16(0); p.deinit()
