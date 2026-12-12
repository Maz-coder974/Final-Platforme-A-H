# ==============================================================================
# Module capteur DHT11 (température et humidité)
# Provenance : adapté du script dht11.py et de main.py du dépôt.
# Modification : regroupé en fonctions réutilisables sans bloquer main.py.
# ==============================================================================

from machine import Pin
from dht import DHT11


def initialiser(pin_dht):
    """Initialise et retourne l'objet capteur DHT11 sur la broche donnée."""
    return DHT11(Pin(pin_dht))


def lire(capteur):
    """
    Lit la température (°C) et l'humidité (%) sur le DHT11.
    Retourne un tuple (temperature, humidite) si la mesure réussit,
    ou None si le capteur ne répond pas (erreur de lecture / checksum).
    """
    try:
        capteur.measure()
        return (capteur.temperature(), capteur.humidity())
    except Exception:
        return None


# Test autonome conservé pour exécuter ce fichier seul sur l'ESP32.
if __name__ == "__main__":
    from time import sleep_ms
    import config

    capteur = initialiser(config.PIN_DHT11)
    sleep_ms(2000)

    for _ in range(5):
        resultat = lire(capteur)
        if resultat is None:
            print("Erreur DHT11")
        else:
            print(resultat[0], "°C |", resultat[1], "%")
        sleep_ms(2000)
