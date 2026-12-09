cat > README.md <<'README_EOF'
# Station météo sur Arduino Nano ESP32

Projet final du cours **420-314 · Automne 2026**. Cette station mesure la température, l’humidité et le niveau sonore. Elle affiche les mesures, la date locale de Laval et le mode actif sur un écran OLED. Le programme est écrit en MicroPython.

## Fonctionnement

- Le **DHT11** mesure la température et l’humidité toutes les deux secondes.
- La **DEL RGB** passe du bleu au rouge selon la température, avec du violet à 20 °C.
- Le **buzzer** se déclenche à partir de **28 °C** ou au-dessus de **65 % d’humidité**.
- Le **bouton** permet de passer du mode normal au mode silencieux.
- Le **micro analogique** mesure le bruit. La mesure est suspendue lorsque le buzzer sonne.
- Au démarrage, le **Nano récupère la date par Wi-Fi (NTP)** et l’affiche au format `JJ/MM/AAAA`, avec les changements d’heure de Laval.

## Câblage

| Composant | Signal | Broche sur le Nano | GPIO |
| --- | --- | --- | ---: |
| DHT11 | Données | D2 | 5 |
| Bouton | Signal | D3 | 6 |
| Micro | Sortie analogique | A0 | 1 |
| DEL RGB | Rouge | D4 | 7 |
| DEL RGB | Bleu | D5 | 8 |
| Buzzer | Signal | D6 | 9 |
| OLED SSD1306 128 × 32 | SDA | A4 | 11 |
| OLED SSD1306 128 × 32 | SCL ou SCK | A5 | 12 |

Débranche l’USB avant de modifier le câblage. Branche l’OLED sur **3V3** et **GND**. Relie les masses des composants au **GND** du Nano. Si un module est alimenté en 5 V, adapte son signal à 3,3 V avant de le relier au Nano. Pour une DEL RGB à anode commune, relie l’anode à **3V3** et ajoute une résistance de **220 à 330 Ω** sur chaque canal si le module n’en intègre pas.

## Installation

Installe [MicroPython pour Arduino Nano ESP32](https://micropython.org/download/ARDUINO_NANO_ESP32/) sur la carte et utilise `mpremote` pour téléverser les fichiers.

1. Depuis le dossier du projet, copie `config.example.py` sous le nom `config.py` lors de la première installation.

   ```bash
   cp config.example.py config.py
   ```

2. Dans `config.py`, vérifie que `CARTE = "nano_esp32"`. Renseigne `WIFI_NOM` et `WIFI_MOT_DE_PASSE` pour un réseau **2,4 GHz** avec Internet. Garde `config.py` hors des commits.
3. Ferme la console série de Pymakr, puis lance `mpremote connect list` pour trouver le port du Nano.
4. Adapte le port dans les commandes suivantes et téléverse le projet.

   ```bash
   PORT=/dev/cu.usbmodem101
   mpremote connect "$PORT" fs cp bouton.py buzzer.py config.py dht11.py essais.py horloge.py lcd.py led.py main.py micro.py ssd1306.py :/ &&
   mpremote connect "$PORT" reset
   ```

## Date et niveau sonore

Quand la date est récupérée, la console affiche `Date synchronisée par NTP.` Le Nano garde la date tant qu’il reste alimenté. Après une coupure, il tente de la récupérer de nouveau au démarrage. Si l’heure est inconnue, la date affiche `--/--/----` et les mesures continuent.

Le micro calcule la valeur efficace **RMS** sur 512 échantillons après avoir retiré la moyenne du signal. Par défaut, le niveau est affiché en **dBFS**. Pour afficher une estimation en **dB SPL** :

1. Place un sonomètre à côté du micro devant un son stable.
2. Arrête la station avec **Ctrl+C** dans la console MicroPython, puis exécute `exec(open("micro.py").read())`.
3. Entre le RMS affiché et la lecture du sonomètre dans `config.py`. Par exemple, `CALIBRATION_BRUIT = (120.5, 70.0)`.
4. Renvoie `config.py` sur le Nano et redémarre.

## Organisation du code

| Fichier | Rôle |
| --- | --- |
| `main.py` | Démarrage et boucle principale |
| `config.example.py` | Modèle de configuration locale |
| `dht11.py`, `micro.py` | Lecture des capteurs |
| `horloge.py` | Synchronisation Wi-Fi et date locale |
| `lcd.py`, `ssd1306.py` | Affichage OLED |
| `bouton.py`, `led.py`, `buzzer.py` | Mode, éclairage et alerte |
| `essais.py` | Tests individuels des composants |

## Dépannage

| Symptôme | Vérification |
| --- | --- |
| OLED noir et scan I²C à `[]` | Vérifier l’alimentation, **SDA → A4** et **SCL/SCK → A5**. Les mesures restent visibles dans la console. |
| `ERREUR DHT11` | Vérifier l’alimentation et le fil de données sur **D2**. |
| Date absente | Vérifier le réseau Wi-Fi et son accès à Internet. |
| Port série occupé | Fermer la console série de Pymakr. |
README_EOF
