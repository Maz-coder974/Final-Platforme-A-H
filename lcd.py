from machine import I2C, Pin
import config


def initialiser():
    from ssd1306 import SSD1306_I2C

    i2c = I2C(0, sda=Pin(config.PIN_SDA), scl=Pin(config.PIN_SCL), freq=100000)
    adresses = i2c.scan()
    print("Peripheriques I2C trouves :", [hex(a) for a in adresses])
    if config.ADRESSE_OLED not in adresses:
        return None
    return SSD1306_I2C(128, 32, i2c, config.ADRESSE_OLED)


def afficher(oled, lignes):
    oled.fill(0)
    for index, ligne in enumerate(lignes):
        oled.text(ligne[:16], 0, index * 8)
    oled.show()


if __name__ == "__main__":
    oled = initialiser()
    if oled is None:
        print("OLED introuvable. Verifie les fils et l'adresse.")
    else:
        afficher(oled, ("STATION METEO", "TEST OLED OK", "128 x 32", "I2C"))
        print("Affichage OK")
