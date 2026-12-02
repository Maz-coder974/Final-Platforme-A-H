Station météo intérieure sur ESP32
Projet final du cours 420-314 — Automne 2026. La station mesure la température, l’humidité et le bruit ambiant. L’écran OLED affiche la date, les mesures du DHT11 et le mode courant. La LED bleue réagit au bruit et le bouton permet de couper l’alerte sonore.
Fonctionnement
- Le DHT11 fournit une mesure toutes les deux secondes. Le buzzer se déclenche à partir de 28 °C ou lorsque l’humidité dépasse 65 %.
- Le microphone fournit une amplitude relative en unités ADC. La LED bleue passe de 0 % à 50 % ou 100 % selon deux seuils définis dans main.py. Les lectures du microphone sont suspendues pendant que le buzzer sonne.
- Le bouton bascule entre le mode normal et le mode silencieux. En mode silencieux, l’alerte reste visible sur l’écran et le buzzer reste éteint.
- Si le DHT11 renvoie une erreur, la station affiche ERREUR DHT11 et réessaie automatiquement.
Matériel et câblage
Le montage utilise un ESP32 avec MicroPython, une breadboard, des fils Dupont, un DHT11, un microphone analogique, un bouton, une LED RGB Keyestudio, un buzzer actif et un écran OLED I²C SSD1306 de 128 × 32 pixels. L’OLED est le composant nouveau du livrable 2.
Signal	Variable dans config.py	ESP32 DevKit V1	Arduino Nano ESP32
DHT11 S	PIN_DHT11	D23 / GPIO 23	D2 / GPIO 5
Bouton S	PIN_BOUTON	D27 / GPIO 27	D3 / GPIO 6
Microphone S	PIN_MICRO	D34 / GPIO 34	A0 / GPIO 1
LED RGB B	PIN_LED_BLEUE	D25 / GPIO 25	D5 / GPIO 8
Buzzer S	PIN_BUZZER	D26 / GPIO 26	D6 / GPIO 9
OLED SDA	PIN_SDA	D21 / GPIO 21	A4 / GPIO 11
OLED SCK ou SCL	PIN_SCL	D22 / GPIO 22	A5 / GPIO 12


Le profil Nano reprend le brochage prévu dans le livrable 1. Vérifiez qu’il correspond au câblage de cette carte. Les valeurs numériques dans config.py sont les numéros GPIO utilisés par MicroPython. Brochage officiel de l’Arduino Nano ESP32
- OLED. Branchez VCC sur 3V3 et GND à la masse commune. À l’initialisation, le pilote cherche l’adresse I²C 0x3C par défaut.
- Bouton, micro, buzzer et DHT11. Pour le câblage direct retenu ici, branchez V sur 3V3, G sur GND et S sur la broche du tableau. Vérifiez la stabilité du DHT11 à 3,3 V, car la fiche du module Keyestudio KS0034 spécifie 5 V. Si vous alimentez ce DHT11 en 5 V, son signal doit passer par un convertisseur de niveau bidirectionnel avant le GPIO. Fiche du DHT11 KS0034
- LED RGB à deux fils. Branchez V sur 3V3 et B sur le GPIO indiqué. Laissez R et G libres. Ici, G désigne la couleur verte. Gardez LED_ACTIVE_BAS = True pour ce branchement.
- Débranchez l’USB avant de modifier un fil.
Installer sur sa carte
1. Ouvrez le dossier du dépôt dans VS Code. Dans le terminal du Mac, créez votre copie de configuration.
   cp -n config.example.py config.py
2. Ouvrez config.py et choisissez CARTE = "devkit_v1" ou CARTE = "nano_esp32". Si votre montage utilise d’autres broches, changez les GPIO dans votre profil local.
3. Dans Pymakr, copiez config.py, main.py, essais.py, lcd.py et ssd1306.py à la racine de l’ESP32. Faites ce transfert sur chaque carte avec sa propre copie de config.py.
4. Redémarrez l’ESP32 pour lancer main.py. À l’apparition de la console Pymakr, la station affiche les mesures ou un message d’erreur si un composant est indisponible.
Le Wi-Fi est facultatif. Pour synchroniser la date, remplissez WIFI_NOM et WIFI_MOT_DE_PASSE dans votre config.py local. Si l’horloge est encore à sa valeur initiale, la station affiche --/--/----.
Essais séparés — Livrable 2
Dans essais.py, choisissez la valeur d’`ESSAI`, enregistrez le fichier et transférez la version modifiée vers l’ESP32. Si main.py tourne, pressez Control + C dans Pymakr pour retrouver l’invite >>>, puis exécutez la commande suivante.
exec(open("/essais.py").read())
Valeur d’`ESSAI`	Résultat attendu
"bouton"	La console affiche 0 → 1 → 0 quand on appuie puis relâche le bouton.
"micro"	L’amplitude varie entre le silence, la voix et un bruit fort.
"buzzer"	Un bip d’environ 300 ms.
"dht"	Cinq relevés de température et d’humidité.
"bleu"	La LED est éteinte, puis à 50 % et à 100 %.
"lcd"	Le scan détecte l’OLED et l’écran affiche STATION METEO et TEST OLED OK.


Pour tester l’intégration, lancez main.py, vérifiez l’affichage des mesures et appuyez sur le bouton pour voir le mode changer. Pour vérifier l’alerte en situation réelle, observez le buzzer en mode normal lorsque la température ou l’humidité franchit un seuil, puis passez en mode silencieux.
Partager le code sur GitHub
Fichier	Rôle	Dans Git
main.py	Programme principal partagé	Oui
essais.py	Tests individuels des modules	Oui
lcd.py et ssd1306.py	Affichage OLED et pilote MicroPython	Oui
config.example.py	Modèle des deux profils	Oui
config.py	Broches et réglages propres à chaque carte	Ignoré par .gitignore
.gitignore et README.md	Règles Git et documentation	Oui


Les modifications communes se font dans les fichiers suivis par Git. Chacun garde son config.py sur son ordinateur et sur son ESP32. Vérifiez que Git ignore le fichier local avec cette commande.
git check-ignore -v config.py
Si Git suivait déjà config.py, la ligne /config.py prend effet une fois le fichier retiré de l’index avec git rm --cached -- config.py. La copie locale est conservée. Documentation de gitignore