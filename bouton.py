from machine import Pin
from time import sleep_ms

bouton = Pin(27, Pin.IN, Pin.PULL_DOWN)
precedent = None

for _ in range(500):
    etat = bouton.value()
    if etat != precedent:
        print("S =", etat)
        precedent = etat
    sleep_ms(20)