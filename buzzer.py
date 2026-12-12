# ==============================================================================
# Module buzzer (alerte sonore sur seuils)
# Version PWM : fonctionne avec un buzzer PASSIF et aussi avec un buzzer ACTIF.
# ==============================================================================

from machine import Pin, PWM

FREQUENCE_BUZZER = 2000   # Hz : son aigu bien audible
VOLUME = 32768            # 50 % du rapport cyclique (16 bits) = volume maximal

_etat = None              # Mémorise l'état pour ne pas reconfigurer à chaque tour


def initialiser(pin_buzzer):
    """Initialise le buzzer en PWM, coupé au démarrage."""
    global _etat
    _etat = False
    return PWM(Pin(pin_buzzer), freq=FREQUENCE_BUZZER, duty_u16=0)


def est_en_alerte(temperature, humidite, seuil_temp=28, seuil_hum=65):
    """Retourne True si température >= seuil_temp OU humidité > seuil_hum."""
    return (temperature >= seuil_temp) or (humidite > seuil_hum)


def commander(pwm_buzzer, actif):
    """Fait sonner (actif=True) ou coupe (actif=False) le buzzer."""
    global _etat
    if actif == _etat:
        return                # Rien à changer : évite de couper le son à chaque tour
    _etat = actif
    pwm_buzzer.duty_u16(VOLUME if actif else 0)


# Test autonome : lancer ce fichier seul sur l'ESP32.
if __name__ == "__main__":
    from time import sleep_ms
    import config

    buzzer = initialiser(config.PIN_BUZZER)
    print("Bip de 1 seconde...")
    commander(buzzer, True)
    sleep_ms(1000)
    commander(buzzer, False)
    print("Fin du test.")

