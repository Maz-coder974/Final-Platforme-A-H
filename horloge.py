# ==============================================================================
# Module horloge interne (RTC) et synchronisation Wi-Fi par NTP
# Provenance : repris de synchroniser_date() et date_oled() de main.py.
# ==============================================================================

from machine import RTC
from time import sleep_ms, ticks_ms, ticks_diff, time, localtime


def synchroniser_date(wifi_nom, wifi_mot_de_passe, delai_ms=8000):
    """
    Connecte le Wi-Fi au démarrage pour régler l'horloge interne via NTP.
    Retourne True si la synchronisation a réussi, False sinon.
    """
    if wifi_nom == "":
        print("Wi-Fi non configuré dans main.py (WIFI_NOM vide).")
        return False

    wifi = None
    try:
        import network
        import ntptime

        wifi = network.WLAN(network.STA_IF)
        wifi.active(True)
        if not wifi.isconnected():
            wifi.connect(wifi_nom, wifi_mot_de_passe)

        debut = ticks_ms()
        while not wifi.isconnected() and ticks_diff(ticks_ms(), debut) < delai_ms:
            sleep_ms(100)

        if wifi.isconnected():
            ntptime.settime()
            print("Date synchronisée par NTP.")
            return True

        print("Wi-Fi indisponible. Date non synchronisée.")
        return False
    except (OSError, ImportError):
        print("Erreur lors de la synchronisation NTP.")
        return False
    finally:
        # On coupe le Wi-Fi après le démarrage pour économiser de l'énergie.
        if wifi is not None:
            wifi.active(False)


def formater_date(decalage_utc=-5):
    """Retourne la date actuelle (JJ/MM/AAAA) depuis la RTC, ou '--/--/----'."""
    if RTC().datetime()[0] < 2026:
        return "--/--/----"
    annee, mois, jour = localtime(time() + decalage_utc * 3600)[:3]
    return "%02d/%02d/%04d" % (jour, mois, annee)
