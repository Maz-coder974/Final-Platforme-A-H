from machine import I2C, Pin


def initialiser(pin_sda=None, pin_scl=None, adresse=None):
    from ssd1306 import SSD1306_I2C

    # Si aucune broche n'est passée (ex. depuis essais.py), on lit config.py.
    if pin_sda is None or pin_scl is None or adresse is None:
        import config
        pin_sda = config.PIN_SDA
        pin_scl = config.PIN_SCL
        adresse = config.ADRESSE_OLED

    i2c = I2C(0, sda=Pin(pin_sda), scl=Pin(pin_scl), freq=100000)
    adresses = i2c.scan()
    print("Peripheriques I2C trouves :", [hex(a) for a in adresses])
    if adresse not in adresses:
        autre_adresse = 0x3D if adresse == 0x3C else 0x3C
        if adresse not in (0x3C, 0x3D) or autre_adresse not in adresses:
            return None
        adresse = autre_adresse
    return SSD1306_I2C(128, 32, i2c, adresse)


def afficher(oled, lignes):
    oled.fill(0)
    for index, ligne in enumerate(lignes):
        oled.text(ligne[:16], 0, index * 8)
    oled.show()


def construire_page(date_texte, dht_pret, mesures_valides,
                    temperature, humidite, bruit_db, mode_texte, bruit_calibre=False):
    """Prépare les 4 lignes (16 car. max) pour afficher toutes les données."""
    ligne_date = "DATE: " + date_texte

    if not dht_pret:
        ligne_meteo = "DHT11: ATTENTE"
    elif not mesures_valides:
        ligne_meteo = "ERREUR DHT11"
    else:
        ligne_meteo = "T:%d C  H:%d %%" % (temperature, humidite)

    if bruit_db is None:
        ligne_bruit = "BRUIT: --"
    elif bruit_calibre:
        ligne_bruit = "BR:%5.1f dB est" % bruit_db
    else:
        ligne_bruit = "BR:%6.1f dBFS" % bruit_db
    ligne_mode = "MODE: " + mode_texte

    return (ligne_date, ligne_meteo, ligne_bruit, ligne_mode)


if __name__ == "__main__":
    oled = initialiser()
    if oled is None:
        print("OLED introuvable. Verifie les fils et l'adresse.")
    else:
        afficher(oled, ("STATION METEO", "TEST OLED OK", "128 x 32", "I2C"))
        print("Affichage OK")
