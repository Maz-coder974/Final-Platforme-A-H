# ==============================================================================
# Module buzzer actif (alerte sonore sur seuils)
# Provenance : repris du fichier buzzer.py et de la logique d'alerte de main.py.
# ==============================================================================

from machine import Pin


def initialiser(pin_buzzer):
    """Initialise le buzzer actif en sortie numérique, coupé au démarrage."""
    return Pin(pin_buzzer, Pin.OUT, value=0)


def est_en_alerte(temperature, humidite, seuil_temp=28, seuil_hum=65):
    """Retourne True si température >= seuil_temp OU humidité > seuil_hum."""
    return (temperature >= seuil_temp) or (humidite > seuil_hum)


def commander(broche_buzzer, actif):
    """Allume (1) ou coupe (0) le buzzer selon la valeur booléenne actif."""
    broche_buzzer.value(1 if actif else 0)


# Test autonome conservé pour exécuter ce fichier seul sur l'ESP32.
if __name__ == "__main__":
    from time import sleep_ms
    import config

    buzzer = initialiser(config.PIN_BUZZER)
    commander(buzzer, True)
    sleep_ms(300)
    commander(buzzer, False)
