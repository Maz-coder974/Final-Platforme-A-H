# ==============================================================================
# Module LED RGB en PWM (dégradé progressif selon la température)
# Provenance : repris de led.py et regler_bleu() de main.py.
# Modification : ajout du canal rouge et du calcul bleu -> violet -> rouge.
# ==============================================================================

from machine import Pin, PWM

PWM_MAX = 65535


def initialiser(pin_bleue, pin_rouge, frequence=1000, active_bas=True):
    """
    Initialise les deux broches PWM (bleu et rouge) de la LED RGB à l'état éteint.
    Retourne le tuple (pwm_bleue, pwm_rouge).
    """
    rapport_eteint = PWM_MAX if active_bas else 0
    pwm_bleue = PWM(Pin(pin_bleue), freq=frequence, duty_u16=rapport_eteint)
    pwm_rouge = PWM(Pin(pin_rouge), freq=frequence, duty_u16=rapport_eteint)
    return (pwm_bleue, pwm_rouge)


def regler_canal(broche_pwm, rapport, active_bas=True):
    """
    Applique une luminosité (0 à 65535) sur un canal PWM.
    Si active_bas est True (anode commune sur 3V3), on inverse le rapport.
    """
    rapport_limite = max(0, min(PWM_MAX, int(rapport)))
    if active_bas:
        rapport_limite = PWM_MAX - rapport_limite
    broche_pwm.duty_u16(rapport_limite)


def eteindre(pwm_bleue, pwm_rouge, active_bas=True):
    """Éteint complètement les canaux rouge et bleu de la LED RGB."""
    regler_canal(pwm_bleue, 0, active_bas)
    regler_canal(pwm_rouge, 0, active_bas)


def mettre_a_jour_temperature(pwm_bleue, pwm_rouge, temperature,
                              temp_min=0, temp_max=40, active_bas=True):
    """
    Fait varier la LED progressivement selon la température (Livrable 1) :
    - à 0 °C  : 100 % bleu, 0 % rouge  -> Bleu
    - à 20 °C : 50 % bleu, 50 % rouge  -> Violet
    - à 40 °C : 0 % bleu, 100 % rouge  -> Rouge
    """
    temp_limitee = max(temp_min, min(temp_max, temperature))
    rapport_rouge = (temp_limitee - temp_min) * PWM_MAX / (temp_max - temp_min)
    rapport_bleu = PWM_MAX - rapport_rouge

    regler_canal(pwm_rouge, rapport_rouge, active_bas)
    regler_canal(pwm_bleue, rapport_bleu, active_bas)


# Test autonome conservé pour exécuter ce fichier seul sur l'ESP32.
if __name__ == "__main__":
    from time import sleep_ms
    import config

    rapport_eteint = PWM_MAX if config.LED_ACTIVE_BAS else 0
    bleu = PWM(Pin(config.PIN_LED_BLEUE), freq=1000, duty_u16=rapport_eteint)
    for luminosite in (0, 50, 100):
        print("LED bleue :", luminosite, "%")
        regler_canal(bleu, PWM_MAX * luminosite // 100, active_bas=config.LED_ACTIVE_BAS)
        sleep_ms(2000)
    regler_canal(bleu, 0, active_bas=config.LED_ACTIVE_BAS)
