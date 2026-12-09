from time import sleep_ms
from machine import Pin, ADC, PWM
from dht import DHT11
import config


# Choisir un seul essai, puis exécuter ce fichier sur l’ESP32.
ESSAI = "dht"  # "dht", "micro", "bouton", "bleu", "rouge", "buzzer" ou "lcd"


if ESSAI == "dht":
    capteur = DHT11(Pin(config.PIN_DHT11))
    sleep_ms(2000)
    for _ in range(5):
        try:
            capteur.measure()
        except Exception:
            print("Erreur DHT11")
        else:
            print(capteur.temperature(), "C |", capteur.humidity(), "%")
        sleep_ms(2000)

elif ESSAI == "micro":
    from time import sleep_us

    micro = ADC(Pin(config.PIN_MICRO), atten=ADC.ATTN_11DB)
    print("Comparer silence, voix et bruit fort.")
    for _ in range(50):
        minimum = maximum = micro.read_u16()
        for _ in range(99):
            sleep_us(400)
            mesure = micro.read_u16()
            minimum = min(minimum, mesure)
            maximum = max(maximum, mesure)
        print("Amplitude :", maximum - minimum)
        sleep_ms(150)

elif ESSAI == "bouton":
    bouton = Pin(config.PIN_BOUTON, Pin.IN, Pin.PULL_DOWN)
    precedent = None
    for _ in range(500):
        etat = bouton.value()
        if etat != precedent:
            print("S =", etat)
            precedent = etat
        sleep_ms(20)

elif ESSAI == "bleu":
    rapport_eteint = 65535 if config.LED_ACTIVE_BAS else 0
    bleu = PWM(Pin(config.PIN_LED_BLEUE), freq=1000, duty_u16=rapport_eteint)
    try:
        for niveau, rapport in ((0, 0), (50, 32768), (100, 65535)):
            bleu.duty_u16(65535 - rapport if config.LED_ACTIVE_BAS else rapport)
            print("Luminosite :", niveau, "%")
            sleep_ms(1500)
    finally:
        bleu.duty_u16(rapport_eteint)
        bleu.deinit()
        Pin(config.PIN_LED_BLEUE, Pin.OUT, value=int(config.LED_ACTIVE_BAS))

elif ESSAI == "rouge":
    rapport_eteint = 65535 if config.LED_ACTIVE_BAS else 0
    rouge = PWM(Pin(config.PIN_LED_ROUGE), freq=1000, duty_u16=rapport_eteint)
    try:
        for niveau, rapport in ((0, 0), (50, 32768), (100, 65535)):
            rouge.duty_u16(65535 - rapport if config.LED_ACTIVE_BAS else rapport)
            print("Luminosite rouge :", niveau, "%")
            sleep_ms(1500)
    finally:
        rouge.duty_u16(rapport_eteint)
        rouge.deinit()
        Pin(config.PIN_LED_ROUGE, Pin.OUT, value=int(config.LED_ACTIVE_BAS))

elif ESSAI == "buzzer":
    buzzer = Pin(config.PIN_BUZZER, Pin.OUT, value=0)
    try:
        buzzer.value(1)
        sleep_ms(300)
    finally:
        buzzer.value(0)

elif ESSAI == "lcd":
    import lcd

    oled = lcd.initialiser()
    if oled is None:
        print("OLED introuvable. Verifie les fils et l'adresse.")
    else:
        lcd.afficher(oled, ("STATION METEO", "TEST OLED OK"))
