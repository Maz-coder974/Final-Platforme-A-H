Station météo sur Arduino Nano ESP32
Projet final du cours 420-314 · Automne 2026. La station mesure la température, l’humidité et le niveau sonore. Elle affiche les mesures, la date locale de Laval et le mode actif sur un écran OLED. Le programme est écrit en MicroPython.
Fonctionnement
- Le DHT11 mesure la température et l’humidité toutes les deux secondes.
- La DEL RGB passe progressivement du bleu au rouge selon la température, avec du violet à 20 °C.
- Le buzzer se déclenche à partir de 28 °C ou au-dessus de 65 % d’humidité. Le bouton bascule entre le mode normal et le mode silencieux.
- Le micro analogique mesure le bruit. Les mesures sont suspendues pendant que le buzzer sonne.
- Au démarrage, le Wi-Fi sert à récupérer la date par NTP. Le Nano affiche ensuite la date locale de Laval au format JJ/MM/AAAA, avec le changement d’heure automatique.
Matériel et câblage
Matériel utilisé : Arduino Nano ESP32, DHT11, micro analogique, bouton-poussoir, DEL RGB à anode commune, buzzer actif, OLED SSD1306 I²C 128 × 32, breadboard et fils.
Composant	Signal	Broche du Nano	GPIO MicroPython
DHT11	Données	D2	5
Bouton	Signal	D3	6
Micro	Sortie analogique	A0	1
DEL RGB	Rouge	D4	7
DEL RGB	Bleu	D5	8
Buzzer	Signal	D6	9
OLED	SDA	A4	11
OLED	SCL, parfois marquée SCK	A5	12


Débranche l’USB avant de modifier le câblage. Alimente l’OLED en 3V3 et relie les masses des modules au GND du Nano. Les entrées du Nano utilisent des signaux de 3,3 V. Si un module exige une alimentation de 5 V, adapte le niveau de son signal avant de le relier au Nano.

Pour la DEL à anode commune, relie l’anode à 3V3. Ajoute une résistance de 220 à 330 Ω sur chaque canal utilisé si le module n’en intègre pas. Un bouton nu se branche entre 3V3 et D3.
Installer sur le Nano
Il faut MicroPython pour Arduino Nano ESP32 sur la carte et mpremote sur l’ordinateur. Le firmware est disponible sur le site de MicroPython.
1. Ouvre le dépôt sur la branche nano-esp32-wifi. Lors de la première installation, crée ta configuration locale.
   cp config.example.py config.py
2. Dans config.py, vérifie que CARTE = "nano_esp32", puis renseigne WIFI_NOM et WIFI_MOT_DE_PASSE pour un réseau 2,4 GHz avec Internet. Garde config.py hors des commits.
3. Ferme la console série de Pymakr si elle utilise le port du Nano. Dans le terminal de l’ordinateur, depuis le dossier du projet, repère le port.
   mpremote connect list
4. Remplace le port de l’exemple par celui du Nano. Transfère les fichiers, puis redémarre la carte.
   PORT=/dev/cu.usbmodem101
   mpremote connect "$PORT" fs cp bouton.py buzzer.py config.py dht11.py essais.py horloge.py lcd.py led.py main.py micro.py ssd1306.py :/ &&
   mpremote connect "$PORT" reset
Vérifier la date
La console affiche Date synchronisée par NTP. quand le réglage réussit. Le Nano garde la date tant qu’il reste alimenté et tente de la récupérer à nouveau après une coupure. Si le démarrage se fait sans Internet, les capteurs continuent de fonctionner et la date peut afficher --/--/----.

Pour régler l’heure par USB, sur macOS ou Linux, utilise le port défini plus haut.
TZ=UTC mpremote connect "$PORT" rtc --set &&
mpremote connect "$PORT" reset
Calibrer le niveau sonore
Le programme retire la moyenne du signal et calcule sa valeur efficace RMS sur 512 échantillons. Par défaut, la lecture est en dBFS, une mesure relative à l’échelle d’entrée du micro. Pour afficher une estimation en dB SPL :
1. Place le micro et un sonomètre côte à côte devant un son stable.
2. Dans la console MicroPython, appuie sur Ctrl+C pour arrêter la station, puis exécute exec(open("micro.py").read()).
3. Note le RMS de référence et le niveau indiqué par le sonomètre pendant le même son. Dans config.py, saisis le couple CALIBRATION_BRUIT = (RMS, dB_SPL). Exemple : CALIBRATION_BRUIT = (120.5, 70.0).
4. Transfère à nouveau config.py et redémarre le Nano.
Le calcul ajoute 20 × log10(RMS / RMS de référence) au niveau mesuré par le sonomètre. La précision dépend du micro et des conditions de calibration.
Fichiers principaux
Fichier	Rôle
main.py	Démarrage et boucle principale
config.example.py	Modèle de configuration à copier en config.py
dht11.py, micro.py	Lecture de la température, de l’humidité et du bruit
horloge.py	Synchronisation NTP et date locale
lcd.py, ssd1306.py	Initialisation et affichage de l’OLED
bouton.py, led.py, buzzer.py	Mode silencieux, DEL et alerte sonore
essais.py	Essais individuels des composants


Dépannage
Symptôme	Vérification
OLED noir et scan I²C à []	Vérifier SDA → A4, SCL/SCK → A5, VCC → 3V3 et GND → GND. Le code accepte 0x3C et 0x3D. Les mesures restent visibles dans la console.
ERREUR DHT11	Vérifier le signal sur D2 et l’alimentation du capteur.
Date absente	Vérifier le Wi-Fi et l’accès à Internet, ou régler l’horloge par USB.
Port série occupé	Déconnecter la carte dans Pymakr et fermer les autres consoles série.
