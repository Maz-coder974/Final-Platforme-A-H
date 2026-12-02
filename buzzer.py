from machine import Pin
from time import sleep_ms

buzzer = Pin(26, Pin.OUT, value=0)

buzzer.value(1)
sleep_ms(300)
buzzer.value(0)