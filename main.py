# ==============================================================================
# Station météorologique intelligente sur ESP32 (MicroPython)
# Cours 420-314 — Programme principal modulaire
# Chaque composant possède son propre fichier importé ici pour garder main.py court.
# ==============================================================================

from time import sleep_ms, ticks_ms, ticks_diff
import dht11
import micro
import led
import buzzer
import bouton
import horloge
import lcd


# ==============================================================================
# SECTION 1 : CONSTANTES (broches, seuils, intervalles, paramètres Wi-Fi)
# Provenance : valeurs reprises du profil "devkit_v1" de config.example.py et
# des fichiers individuels du dépôt (canal rouge ajouté sur GPIO 33).
# ==============================================================================

# --- Broches GPIO de l'ESP32 ---
PIN_DHT11 = 23       # Capteur DHT11 (dht11.py)
PIN_BOUTON = 27      # Bouton-poussoir PULL_DOWN (bouton.py)
PIN_MICRO = 34       # Capteur sonore analogique sur ADC1 (micro.py)
PIN_LED_BLEUE = 25   # Canal bleu de la LED RGB en PWM (led.py)
PIN_LED_ROUGE = 33   # Canal rouge ajouté pour le dégradé bleu -> violet -> rouge
PIN_BUZZER = 26      # Buzzer actif (buzzer.py)
PIN_SDA = 21         # Bus I2C SDA pour l'écran OLED (config.example.py)
PIN_SCL = 22         # Bus I2C SCL pour l'écran OLED (config.example.py)

# --- Paramètres écran OLED I2C ---
UTILISER_OLED = True
ADRESSE_OLED = 0x3C

# --- Paramètres LED RGB (PWM) ---
LED_ACTIVE_BAS = True  # True = anode commune sur 3V3 ; False = cathode commune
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
DELAI_WIFI_MS = 8000        # Attente maximale Wi-Fi au démarrage

# --- Paramètres bruit et formule dB (estimés, capteur non calibré) ---
NB_ECHANTILLONS_AMPLITUDE = 50
NB_MESURES_MOYENNE = 4
DELAI_ECHANTILLON_US = 400
AMPLITUDE_REFERENCE = 500
DB_REFERENCE = 40
DB_MIN = 30
DB_MAX = 100

# --- Paramètres Wi-Fi et fuseau horaire (AUCUN vrai mot de passe dans le code) ---
WIFI_NOM = "Ayoub-Hamza"              # Mettre le nom de ton réseau Wi-Fi avant le téléversement
WIFI_MOT_DE_PASSE = "12345678"     # Mettre le mot de passe Wi-Fi avant le téléversement
DECALAGE_UTC = -5          # Heure normale de l'Est (Laval / Montréal : UTC-5)


# ==============================================================================
# SECTION 2 : INITIALISATION DES MODULES MATÉRIELS
# ==============================================================================
capteur_dht = dht11.initialiser(PIN_DHT11)
capteur_micro = micro.initialiser(PIN_MICRO)
led_bleue, led_rouge = led.initialiser(PIN_LED_BLEUE, PIN_LED_ROUGE, FREQUENCE_PWM, LED_ACTIVE_BAS)
sortie_buzzer = buzzer.initialiser(PIN_BUZZER)
bouton.initialiser(PIN_BOUTON)


# ==============================================================================
# SECTION 3 : PROGRAMME PRINCIPAL (boucle non bloquante avec ticks_ms)
# ==============================================================================

def principal():
    """Initialise l'OLED et la date, puis coordonne tous les modules."""
    oled = None
    if UTILISER_OLED:
        try:
            oled = lcd.initialiser(PIN_SDA, PIN_SCL, ADRESSE_OLED)
        except (OSError, ImportError) as erreur:
            print("Erreur OLED :", erreur)

        if oled is not None:
            lcd.afficher(oled, ("STATION METEO", "DEMARRAGE..."))
        else:
            print("OLED introuvable. Affichage dans la console.")

    wifi_ok = horloge.synchroniser_date(WIFI_NOM, WIFI_MOT_DE_PASSE, DELAI_WIFI_MS)
    if not wifi_ok and oled is not None:
        lcd.afficher(oled, ("STATION METEO", "WIFI INDISPO", "DATE NON REGLEE", "PATIENTE..."))

    maintenant = ticks_ms()
    derniere_mesure_dht = maintenant
    dernier_bruit = maintenant

    dht_pret = False
    mesures_valides = False
    alerte = False
    temperature = 0
    humidite = 0
    bruit_db = DB_MIN
    derniere_page = None

    while True:
        maintenant = ticks_ms()

        # 1) Bouton-poussoir (bascule entre mode normal et mode silencieux)
        silencieux = bouton.lire_mode_silencieux(maintenant, DELAI_REBOND_MS)

        # 2) Capteur DHT11 toutes les 2 secondes (sans bloquer)
        if ticks_diff(maintenant, derniere_mesure_dht) >= INTERVALLE_DHT_MS:
            derniere_mesure_dht = maintenant
            dht_pret = True
            resultat = dht11.lire(capteur_dht)

            if resultat is None:
                mesures_valides = False
                alerte = False
                led.eteindre(led_bleue, led_rouge, LED_ACTIVE_BAS)
                print("Erreur DHT11. Nouvel essai automatique dans 2 secondes.")
            else:
                temperature, humidite = resultat
                mesures_valides = True
                alerte = buzzer.est_en_alerte(temperature, humidite, SEUIL_TEMP, SEUIL_HUM)
                led.mettre_a_jour_temperature(
                    led_bleue, led_rouge, temperature,
                    TEMP_LED_MIN, TEMP_LED_MAX, LED_ACTIVE_BAS
                )
                print("Temp :", temperature, "C | Hum :", humidite, "% | Bruit :", bruit_db, "dB (estim.)")

        # 3) Commande du buzzer selon les seuils et le mode silencieux
        buzzer_actif = alerte and (not silencieux)
        buzzer.commander(sortie_buzzer, buzzer_actif)

        # 4) Mesure du bruit en dB (suspendue pendant que le buzzer sonne)
        if buzzer_actif:
            dernier_bruit = maintenant
        elif ticks_diff(maintenant, dernier_bruit) >= INTERVALLE_BRUIT_MS:
            dernier_bruit = maintenant
            bruit_db = micro.mesurer_bruit_db(
                capteur_micro,
                NB_ECHANTILLONS_AMPLITUDE,
                NB_MESURES_MOYENNE,
                DELAI_ECHANTILLON_US,
                AMPLITUDE_REFERENCE,
                DB_REFERENCE,
                DB_MIN,
                DB_MAX
            )

        # 5) Mise à jour de l'écran OLED uniquement si le texte change
        if alerte:
            mode_texte = "SIL ALERTE" if silencieux else "ALERTE"
        else:
            mode_texte = "SILENCE" if silencieux else "NORMAL"

        if dht_pret or wifi_ok:
            page = lcd.construire_page(
                horloge.formater_date(DECALAGE_UTC),
                dht_pret,
                mesures_valides,
                temperature,
                humidite,
                bruit_db,
                mode_texte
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
        led.eteindre(led_bleue, led_rouge, LED_ACTIVE_BAS)
