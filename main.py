# ==============================================================================
# Station météorologique intelligente sur ESP32 (MicroPython)
# Cours 420-314 — Programme principal modulaire
# Chaque composant possède son propre fichier importé ici pour garder main.py court.
# ==============================================================================

from time import sleep_ms, ticks_ms, ticks_diff
import config
import dht11
import micro
import led
import buzzer
import bouton
import horloge
import lcd


# ==============================================================================
# SECTION 1 : CONSTANTES (seuils et intervalles)
# ==============================================================================

# --- Paramètres LED RGB (PWM) ---
FREQUENCE_PWM = 1000
TEMP_LED_MIN = 0       # 0 °C -> Bleu
TEMP_LED_MAX = 40      # 40 °C -> Rouge (violet à 20 °C)

# --- Seuils d'alerte du buzzer ---
SEUIL_TEMP = 28        # Sonne si température >= 28 °C
SEUIL_HUM = 65         # Sonne si humidité > 65 %

# --- Intervalles de temps (ticks_ms, sans long sleep bloquant) ---
INTERVALLE_DHT_MS = 2000    # Lecture du DHT11 toutes les 2 secondes
INTERVALLE_BRUIT_MS = 300   # Mesure du bruit toutes les 300 ms
DELAI_REBOND_MS = 30        # Anti-rebond du bouton (30 ms)
DELAI_WIFI_MS = 12000        # Attente maximale Wi-Fi au démarrage

# ==============================================================================
# SECTION 2 : INITIALISATION DES MODULES MATÉRIELS
# ==============================================================================
capteur_dht = dht11.initialiser(config.PIN_DHT11)
capteur_micro = micro.initialiser(config.PIN_MICRO)
led_bleue, led_rouge = led.initialiser(
    config.PIN_LED_BLEUE, config.PIN_LED_ROUGE, FREQUENCE_PWM, config.LED_ACTIVE_BAS
)
sortie_buzzer = buzzer.initialiser(config.PIN_BUZZER)
bouton.initialiser(config.PIN_BOUTON)


# ==============================================================================
# SECTION 3 : PROGRAMME PRINCIPAL (boucle non bloquante avec ticks_ms)
# ==============================================================================

def principal():
    """Initialise l'OLED et la date, puis coordonne tous les modules."""
    oled = None
    if config.UTILISER_OLED:
        try:
            oled = lcd.initialiser(config.PIN_SDA, config.PIN_SCL, config.ADRESSE_OLED)
        except (OSError, ImportError) as erreur:
            print("Erreur OLED :", erreur)

        if oled is not None:
            lcd.afficher(oled, ("STATION METEO", "DEMARRAGE..."))
        else:
            print("OLED introuvable. Affichage dans la console.")

    horloge.synchroniser_date(config.WIFI_NOM, config.WIFI_MOT_DE_PASSE, DELAI_WIFI_MS)
    date_texte = horloge.formater_date()
    print("Date locale :", date_texte)

    maintenant = ticks_ms()
    derniere_mesure_dht = maintenant
    dernier_bruit = maintenant

    dht_pret = False
    mesures_valides = False
    alerte = False
    temperature = 0
    humidite = 0
    bruit_db = None
    bruit_calibre = config.CALIBRATION_BRUIT is not None
    derniere_lecture_date = maintenant
    derniere_page = None

    while True:
        maintenant = ticks_ms()

        # 1) Bouton-poussoir (bascule entre mode normal et mode silencieux)
        silencieux = bouton.lire_mode_silencieux(maintenant, DELAI_REBOND_MS)

        # 2) Capteur DHT11 toutes les 2 secondes (sans bloquer)
        if ticks_diff(maintenant, derniere_mesure_dht) >= INTERVALLE_DHT_MS:
            derniere_mesure_dht = maintenant
            mesures_precedentes_valides = mesures_valides
            resultat = dht11.lire(capteur_dht)

            if resultat is None:
                mesures_valides = False
                alerte = False
                led.eteindre(led_bleue, led_rouge, config.LED_ACTIVE_BAS)
                if not dht_pret or mesures_precedentes_valides:
                    print("DHT11 indisponible. Nouvel essai toutes les 2 secondes.")
            else:
                temperature, humidite = resultat
                mesures_valides = True
                alerte = buzzer.est_en_alerte(temperature, humidite, SEUIL_TEMP, SEUIL_HUM)
                led.mettre_a_jour_temperature(
                    led_bleue, led_rouge, temperature,
                    TEMP_LED_MIN, TEMP_LED_MAX, config.LED_ACTIVE_BAS
                )
            dht_pret = True

        # 3) Commande du buzzer selon les seuils et le mode silencieux
        buzzer_actif = alerte and (not silencieux)
        buzzer.commander(sortie_buzzer, buzzer_actif)

        # 4) Mesure du bruit en dB (suspendue pendant que le buzzer sonne)
        if buzzer_actif:
            dernier_bruit = maintenant
            bruit_db = None
        elif ticks_diff(maintenant, dernier_bruit) >= INTERVALLE_BRUIT_MS:
            dernier_bruit = maintenant
            rms = micro.mesurer_rms(capteur_micro)
            bruit_db = micro.niveau_db(rms, config.CALIBRATION_BRUIT)

        # 5) Mise à jour de l'écran OLED uniquement si le texte change
        if alerte:
            mode_texte = "SIL ALERTE" if silencieux else "ALERTE"
        else:
            mode_texte = "SILENCE" if silencieux else "NORMAL"

        if ticks_diff(maintenant, derniere_lecture_date) >= 1000:
            derniere_lecture_date = maintenant
            date_texte = horloge.formater_date()

        page = lcd.construire_page(
            date_texte, dht_pret, mesures_valides, temperature, humidite,
            bruit_db, mode_texte, bruit_calibre
        )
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
        buzzer.commander(sortie_buzzer, False)
        led.eteindre(led_bleue, led_rouge, config.LED_ACTIVE_BAS)
