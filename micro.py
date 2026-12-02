from machine import ADC, Pin
from time import sleep_us, sleep_ms

micro = ADC(Pin(34), atten=ADC.ATTN_11DB)

for _ in range(50):
    minimum = maximum = micro.read_u16()

    for _ in range(99):
        sleep_us(400)
        valeur = micro.read_u16()
        minimum = min(minimum, valeur)
        maximum = max(maximum, valeur)

    print("Amplitude :", maximum - minimum)
    sleep_ms(150)