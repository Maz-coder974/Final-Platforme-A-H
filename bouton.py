# ==============================================================================
# Module bouton-poussoir avec anti-rebond non bloquant (ticks_ms)
# Provenance : repris de bouton.py (PULL_DOWN) et de l'anti-rebond de main.py.
# ==============================================================================

from machine import Pin
from time import ticks_ms, ticks_diff

_bouton = None
_silencieux = False
_etat_stable = 0
_derniere_lecture = 0
_debut_rebond = 0


def initialiser(pin_bouton):
    """Initialise le bouton-poussoir en entrée PULL_DOWN et ses variables d'état."""
    global _bouton, _silencieux, _etat_stable, _derniere_lecture, _debut_rebond

    _bouton = Pin(pin_bouton, Pin.IN, Pin.PULL_DOWN)
    _silencieux = False
    _etat_stable = 0
    _derniere_lecture = _bouton.value()
    _debut_rebond = ticks_ms()


def lire_mode_silencieux(maintenant, delai_rebond_ms=30):
    """
    Lit le bouton sans bloquer le programme grâce à ticks_ms().
    Si un appui reste stable pendant delai_rebond_ms, alterne entre mode normal
    (False) et mode silencieux (True), puis retourne l'état actuel du mode.
    """
    global _silencieux, _etat_stable, _derniere_lecture, _debut_rebond

    lecture = _bouton.value()
    if lecture != _derniere_lecture:
        _derniere_lecture = lecture
        _debut_rebond = maintenant

    if lecture != _etat_stable and ticks_diff(maintenant, _debut_rebond) >= delai_rebond_ms:
        _etat_stable = lecture
        if _etat_stable == 1:
            _silencieux = not _silencieux

    return _silencieux


# Test autonome conservé pour exécuter ce fichier seul sur l'ESP32.
if __name__ == "__main__":
    from time import sleep_ms
    import config

    broche = Pin(config.PIN_BOUTON, Pin.IN, Pin.PULL_DOWN)
    precedent = None
    for _ in range(500):
        etat = broche.value()
        if etat != precedent:
            print("S =", etat)
            precedent = etat
        sleep_ms(20)
