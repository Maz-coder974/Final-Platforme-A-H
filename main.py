from machine import Pin, ADC, PWM, RTC
from time import sleep_ms, sleep_us, ticks_ms, ticks_diff, time, localtime
from dht import DHT11
import config
import lcd


SEUIL_TEMP = 28
SEUIL_HUM = 65
# Valeurs de départ à ajuster avec les amplitudes imprimées par essais.py.
SEUIL_BRUIT_MODERE = 2000
SEUIL_BRUIT_FORT = 6000

dht11 = DHT11(Pin(config.PIN_DHT11))
bouton = Pin(config.PIN_BOUTON, Pin.IN, Pin.PULL_DOWN)
micro = ADC(Pin(config.PIN_MICRO), atten=ADC.ATTN_11DB)
bleu_eteint = 65535 if config.LED_ACTIVE_BAS else 0
bleu = PWM(Pin(config.PIN_LED_BLEUE), freq=1000, duty_u16=bleu_eteint)
buzzer = Pin(config.PIN_BUZZER, Pin.OUT, value=0)


def regler_bleu(rapport):
    if config.LED_ACTIVE_BAS:
        rapport = 65535 - rapport
    bleu.duty_u16(rapport)


def synchroniser_date():
    if config.WIFI_NOM == "":
        return

    wifi = None
    try:
        import network
        import ntptime

        wifi = network.WLAN(network.STA_IF)
        wifi.active(True)
        if not wifi.isconnected():
            wifi.connect(config.WIFI_NOM, config.WIFI_MOT_DE_PASSE)
        debut = ticks_ms()
        while not wifi.isconnected() and ticks_diff(ticks_ms(), debut) < 8000:
            sleep_ms(100)

        if wifi.isconnected():
            ntptime.settime()
        else:
            print("Wi-Fi indisponible. Vérifier la date de la RTC.")
    except (OSError, ImportError):
        print("Synchronisation impossible. Vérifier la date de la RTC.")
    finally:
        if wifi is not None:
            wifi.active(False)


def date_oled():
    if RTC().datetime()[0] < 2026:
        return "--/--/----"
    annee, mois, jour = localtime(time() + config.UTC_LAVAL * 3600)[:3]
    return "%02d/%02d/%04d" % (jour, mois, annee)


def mesurer_bruit():
    minimum = maximum = micro.read_u16()
    for _ in range(99):
        sleep_us(400)
        mesure = micro.read_u16()
        minimum = min(minimum, mesure)
        maximum = max(maximum, mesure)
    return maximum - minimum


def principal():
    oled = None
    if config.UTILISER_OLED:
        try:
            oled = lcd.initialiser()
        except (OSError, ImportError) as erreur:
            print("Erreur OLED :", erreur)
        if oled is not None:
            lcd.afficher(oled, ("STATION METEO", "DEMARRAGE"))
        else:
            print("OLED indisponible. Affichage dans la console.")
    synchroniser_date()
    sleep_ms(2000)  # Laisser le DHT11 se stabiliser après la mise sous tension.

    silencieux = False
    etat_bouton = 0
    derniere_lecture = bouton.value()
    debut_etat = ticks_ms()
    derniere_mesure_dht = None
    dernier_bruit = None
    derniere_page = None
    mesures_valides = False
    alerte = False

    while True:
        maintenant = ticks_ms()

        # Confirmer un niveau stable pendant 30 ms avant de changer de mode.
        lecture = bouton.value()
        if lecture != derniere_lecture:
            derniere_lecture = lecture
            debut_etat = maintenant
        if lecture != etat_bouton and ticks_diff(maintenant, debut_etat) >= 30:
            etat_bouton = lecture
            if etat_bouton == 1:
                silencieux = not silencieux

        if derniere_mesure_dht is None or ticks_diff(maintenant, derniere_mesure_dht) >= 2000:
            derniere_mesure_dht = maintenant
            try:
                dht11.measure()
            except Exception:  # Absence de réponse ou erreur de contrôle de la mesure.
                mesures_valides = False
                alerte = False
                print("Erreur DHT11. Nouvel essai dans 2 secondes.")
            else:
                temperature = dht11.temperature()
                humidite = dht11.humidity()
                mesures_valides = True
                alerte = temperature >= SEUIL_TEMP or humidite > SEUIL_HUM
                print("Température :", temperature, "C | Humidité :", humidite, "%")

        buzzer_actif = alerte and not silencieux
        buzzer.value(int(buzzer_actif))

        if buzzer_actif:
            # Garder la dernière luminosité et attendre 150 ms après le buzzer.
            dernier_bruit = maintenant
        elif dernier_bruit is None or ticks_diff(maintenant, dernier_bruit) >= 150:
            dernier_bruit = maintenant
            amplitude = mesurer_bruit()
            if amplitude >= SEUIL_BRUIT_FORT:
                regler_bleu(65535)
            elif amplitude >= SEUIL_BRUIT_MODERE:
                regler_bleu(32768)
            else:
                regler_bleu(0)

        mode = "SILENCE" if silencieux else "NORMAL"
        if alerte:
            mode = "SIL ALERTE" if silencieux else "ALERTE"

        if mesures_valides:
            ligne_temp = "TEMP: %d C" % temperature
            ligne_hum = "HUM : %d %%" % humidite
        else:
            ligne_temp = "ERREUR DHT11"
            ligne_hum = "NOUVEL ESSAI"

        page = ("DATE " + date_oled(), ligne_temp, ligne_hum, "MODE: " + mode)
        if page != derniere_page:
            if oled is not None:
                lcd.afficher(oled, page)
            else:
                print(" | ".join(page))
            derniere_page = page

        sleep_ms(10)


if __name__ == "__main__":
    try:
        principal()
    finally:
        buzzer.value(0)
        regler_bleu(0)
