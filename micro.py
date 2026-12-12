"""Mesure RMS du signal du micro et conversion logarithmique."""

from machine import ADC, Pin
from time import sleep_ms, sleep_us
from math import log10, sqrt

# Le code ADC de 16 bits est ramené à une plage de 0 à 4095.
REFERENCE_ADC = 2048


def initialiser(pin_micro):
    return ADC(Pin(pin_micro), atten=ADC.ATTN_11DB)


def mesurer_rms(capteur, nb_echantillons=512, delai_us=125):
    """Calcule la valeur efficace des variations autour de la moyenne."""
    somme = 0
    carres = 0
    for _ in range(nb_echantillons):
        valeur = (capteur.read_u16() >> 4) - REFERENCE_ADC
        somme += valeur
        carres += valeur * valeur
        sleep_us(delai_us)
    moyenne = somme / nb_echantillons
    variance = carres / nb_echantillons - moyenne * moyenne
    return sqrt(max(0, variance))


def niveau_db(rms, calibration=None):
    """Retourne des dBFS sans calibration ou une estimation en dB SPL."""
    if rms <= 0:
        return None
    rms_ref, db_ref = (REFERENCE_ADC, 0) if calibration is None else calibration
    return db_ref + 20 * log10(rms / rms_ref)


def mesurer_reference(capteur):
    """Moyenne en énergie de dix fenêtres à niveau sonore stable."""
    carres = 0
    for _ in range(10):
        rms = mesurer_rms(capteur)
        print("RMS :", round(rms, 1))
        carres += rms * rms
        sleep_ms(100)
    print("RMS de référence :", round(sqrt(carres / 10), 1))


if __name__ == "__main__":
    import config

    mesurer_reference(initialiser(config.PIN_MICRO))
