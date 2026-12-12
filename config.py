# Copier ce fichier sous le nom config.py sur ton Mac et sur ton ESP32.
# Choisir le profil qui correspond à ta carte et à ton câblage.
CARTE = "nano_esp32"  # "devkit_v1" ou "nano_esp32"



if CARTE == "devkit_v1":
    PIN_DHT11 = 23
    PIN_BOUTON = 27
    PIN_MICRO = 34
    PIN_LED_BLEUE = 25
    PIN_LED_ROUGE = 33
    PIN_BUZZER = 26
    PIN_SDA = 21
    PIN_SCL = 22
elif CARTE == "nano_esp32":
    # Reprend le brochage du livrable 1. Vérifier le câblage de cette carte.
    PIN_DHT11 = 5       # D2
    PIN_BOUTON = 6      # D3
    PIN_MICRO = 1       # A0
    PIN_LED_BLEUE = 8   # D5
    PIN_LED_ROUGE = 7   # D4
    PIN_BUZZER = 9      # D6
    PIN_SDA = 11       # A4
    PIN_SCL = 12       # A5
else:
    raise ValueError("Choisir devkit_v1 ou nano_esp32 dans config.py.")

# True si V de la LED RGB est relié à 3V3 et B directement au GPIO.
# False si le GPIO commande la LED via le transistor NPN du schéma à 5 V.
LED_ACTIVE_BAS = True

UTILISER_OLED = True
ADRESSE_OLED = 0x3C

# Facultatif. Remplir seulement dans ta copie locale config.py.
WIFI_NOM = "Ayoub"
WIFI_MOT_DE_PASSE = "Hamza123"
# Ex. (120.5, 70.0) = (RMS mesuré sur le Nano, dB SPL lus sur le sonomètre).
CALIBRATION_BRUIT = (120.5, 70.0)
