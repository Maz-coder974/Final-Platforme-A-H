from machine import Pin, PWM
from time import sleep_ms

bleu = PWM(Pin(25), freq=1000, duty_u16=65535)

for luminosite in (0, 50, 100):
    print("LED bleue :", luminosite, "%")
    bleu.duty_u16(65535 * (100 - luminosite) // 100)
    sleep_ms(2000)

bleu.duty_u16(65535)