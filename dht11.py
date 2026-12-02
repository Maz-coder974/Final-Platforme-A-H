from machine import Pin
from dht import DHT11
from time import sleep_ms

capteur = DHT11(Pin(23))
sleep_ms(2000)

for _ in range(5):
    try:
        capteur.measure()
        print(capteur.temperature(), "°C |", capteur.humidity(), "%")
    except Exception as erreur:
        print("Erreur DHT11 :", erreur)

    sleep_ms(2000)