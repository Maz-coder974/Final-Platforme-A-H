"""Horloge du Nano en UTC et affichage de la date locale à Laval."""

from time import gmtime, sleep_ms, ticks_diff, ticks_ms, time


def synchroniser_date(wifi_nom, wifi_mot_de_passe, delai_ms=12000):
    if not wifi_nom:
        print("Wi-Fi non configuré dans config.py. Réglage USB possible.")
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
        if not wifi.isconnected():
            print("Wi-Fi indisponible. Réglage USB possible.")
            return False

        # Laisser le temps au partage de connexion de donner un DNS valide
        sleep_ms(2000)

        # Plusieurs essais. Les adresses IP servent si le DNS ne répond pas (-202).
        serveurs = ("pool.ntp.org", "time.google.com", "162.159.200.1", "216.239.35.0")
        for essai in range(3):
            for serveur in serveurs:
                ntptime.host = serveur
                try:
                    ntptime.settime()
                    print("Date synchronisée par NTP (" + serveur + ").")
                    return True
                except OSError as erreur:
                    print("NTP", serveur, ":", erreur)
            sleep_ms(1000)
    except (OSError, ImportError) as erreur:
        print("Synchronisation indisponible :", erreur)
    finally:
        if wifi is not None:
            wifi.active(False)
    return False


def decalage_laval(utc):
    """Retourne UTC-5 ou UTC-4 selon les règles de Laval."""
    mois, jour, heure = utc[1:4]
    semaine = utc[6]
    # Le dimanche est le jour 6 dans gmtime().
    premier_dimanche = 1 + (jour + 5 - semaine) % 7
    if mois == 3:
        debut = premier_dimanche + 7
        ete = (jour, heure) >= (debut, 7)
    elif mois == 11:
        ete = (jour, heure) < (premier_dimanche, 6)
    else:
        ete = 3 < mois < 11
    return -4 if ete else -5


def formater_date():
    maintenant = time()
    utc = gmtime(maintenant)
    if utc[0] < 2026:
        return "--/--/----"
    annee, mois, jour = gmtime(maintenant + decalage_laval(utc) * 3600)[:3]
    return "%02d/%02d/%04d" % (jour, mois, annee)