# ==============================================================================
# Module microphone analogique (estimation du bruit en dB)
# Provenance : boucle d'amplitude reprise de micro.py et main.py du dépôt.
# Ajout : moyenne sur plusieurs mesures et conversion en décibels (dB).
# ==============================================================================

from machine import ADC, Pin
from time import sleep_us
from math import log10


def initialiser(pin_micro):
    """Initialise le microphone sur une broche ADC1 (ex. GPIO 34) jusqu'à 3,3 V."""
    return ADC(Pin(pin_micro), atten=ADC.ATTN_11DB)


def mesurer_amplitude(capteur, nb_echantillons=50, delai_us=400):
    """
    Mesure l'amplitude crête à crête du signal sonore sur un court bloc.
    On cherche l'écart entre le plus grand pic et le plus petit creux.
    """
    minimum = maximum = capteur.read_u16()
    for _ in range(nb_echantillons - 1):
        sleep_us(delai_us)
        mesure = capteur.read_u16()
        if mesure < minimum:
            minimum = mesure
        if mesure > maximum:
            maximum = mesure
    return maximum - minimum


def mesurer_bruit_db(capteur, nb_echantillons=50, nb_mesures=4, delai_us=400,
                     amplitude_ref=500, db_ref=40, db_min=30, db_max=100):
    """
    Prend plusieurs mesures d'amplitude, calcule leur moyenne, puis convertit
    cette moyenne en décibels (dB) estimés.

    Explication simple de la formule :
    - Le niveau sonore évolue de façon logarithmique : quand l'amplitude double,
      on ajoute environ +6 dB.
    - Formule : dB = db_ref + 20 * log10(amplitude_moyenne / amplitude_ref)
    - On force amplitude_moyenne >= 1 pour éviter log10(0) (erreur mathématique).
    - IMPORTANT : valeur ESTIMÉE, car le micro n'est pas calibré avec un sonomètre.
    """
    somme_amplitudes = 0
    for _ in range(nb_mesures):
        somme_amplitudes += mesurer_amplitude(capteur, nb_echantillons, delai_us)

    amplitude_moyenne = somme_amplitudes / nb_mesures
    if amplitude_moyenne < 1:
        amplitude_moyenne = 1

    db_estime = db_ref + 20 * log10(amplitude_moyenne / amplitude_ref)
    return max(db_min, min(db_max, int(round(db_estime))))


# Test autonome conservé pour exécuter ce fichier seul sur l'ESP32.
if __name__ == "__main__":
    from time import sleep_ms

    micro = initialiser(34)
    for _ in range(50):
        amp = mesurer_amplitude(micro, nb_echantillons=100, delai_us=400)
        db = mesurer_bruit_db(micro)
        print("Amplitude :", amp, "| Bruit estimé :", db, "dB")
        sleep_ms(150)
