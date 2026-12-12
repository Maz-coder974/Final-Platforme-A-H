# ==============================================================================
# Test du buzzer (actif ET passif) — à lancer seul sur l'ESP32
# Utilise la broche définie dans config.PIN_BUZZER
# ==============================================================================

from machine import Pin, PWM
from time import sleep_ms
import config

BROCHE = config.PIN_BUZZER
print("Test du buzzer sur la broche GPIO", BROCHE)

# ------------------------------------------------------------------------------
# TEST 1 : buzzer ACTIF (il sonne tout seul quand on lui donne du courant)
# ------------------------------------------------------------------------------
print("\nTEST 1 : buzzer actif -> 3 bips (1 = allumé, 0 = éteint)")
buzzer = Pin(BROCHE, Pin.OUT, value=0)
for i in range(3):
    print("  bip", i + 1)
    buzzer.value(1)
    sleep_ms(400)
    buzzer.value(0)
    sleep_ms(400)

sleep_ms(1000)

# ------------------------------------------------------------------------------
# TEST 2 : buzzer PASSIF (il a besoin d'un signal PWM pour faire un son)
# ------------------------------------------------------------------------------
print("\nTEST 2 : buzzer passif -> notes Do Ré Mi Fa Sol (PWM)")
pwm = PWM(Pin(BROCHE), freq=1000, duty_u16=0)
for nom, frequence in (("Do", 523), ("Re", 587), ("Mi", 659), ("Fa", 698), ("Sol", 784)):
    print("  note", nom, frequence, "Hz")
    pwm.freq(frequence)
    pwm.duty_u16(32768)   # 50 % = volume maximal
    sleep_ms(400)
    pwm.duty_u16(0)
    sleep_ms(100)

pwm.deinit()
Pin(BROCHE, Pin.OUT, value=0)   # on coupe la broche à la fin

print("\nFin du test.")
print("- Son au TEST 1  -> buzzer ACTIF : buzzer.py est correct.")
print("- Son seulement au TEST 2 -> buzzer PASSIF : il faut utiliser le PWM.")
print("- Aucun son -> vérifier le câblage et la broche dans config.py.")
