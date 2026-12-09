# Station météorologique intelligente sur ESP32 (MicroPython)

Projet final du cours **420-314 — Automne 2026** (niveau cégep).  
La station mesure en continu la **température**, l'**humidité** et le **niveau sonore estimé (dB)** d'une pièce, affiche ces données avec la **date** et le **mode** sur un écran OLED I²C, adapte la couleur d'une **LED RGB** selon la température et déclenche un **buzzer** lorsque les seuils d'alerte sont dépassés.

---

## 1. Liste des composants

| Composant | Quantité | Rôle dans le projet |
| :--- | :---: | :--- |
| Arduino Nano ESP32 (profil `nano_esp32`) | 1 | Microcontrôleur principal (MicroPython, Wi-Fi NTP, ADC1, PWM, I²C) |
| Capteur DHT11 (ex. Keyestudio KS0034) | 1 | Mesure de température (°C) et d'humidité (%) |
| Capteur sonore analogique (microphone) | 1 | Mesure du bruit ambiant sur entrée ADC1 (estimation en dB) |
| Écran OLED I²C SSD1306 (128 × 32 pixels) | 1 | Affiche la date, la température, l'humidité, les dB estimés et le mode |
| LED RGB Keyestudio (anode commune) | 1 | Dégradé progressif PWM : bleu (0 °C) → violet (20 °C) → rouge (40 °C) |
| Buzzer actif | 1 | Alerte sonore si température ≥ 28 °C ou humidité > 65 % |
| Bouton-poussoir | 1 | Alterne entre le mode normal et le mode silencieux (anti-rebond logiciel) |
| Breadboard, fils Dupont et résistances (220 Ω au besoin) | — | Câblage et protection des DEL si non intégrée au module |

---

## 2. Tableau des branchements (correspondant au code final)

Le profil actif est `nano_esp32` dans `config.py`. Les étiquettes D/A servent au câblage et MicroPython utilise les numéros GPIO.

| Composant | Broche du Nano | GPIO |
| --- | --- | ---: |
| DHT11, signal | D2 | 5 |
| Bouton, signal | D3 | 6 |
| Micro, sortie analogique | A0 | 1 |
| DEL RGB, rouge | D4 | 7 |
| DEL RGB, bleu | D5 | 8 |
| Buzzer, signal | D6 | 9 |
| OLED, SDA | A4 | 11 |
| OLED, SCL | A5 | 12 |

Branche l’OLED sur `3V3` et `GND`. Relie les masses des modules à `GND`. Les signaux reliés au Nano doivent rester à 3,3 V maximum. Si ton module DHT11 exige une alimentation à 5 V, utilise un convertisseur de niveau pour son signal. Pour la DEL RGB à anode commune, relie l’anode à `3V3`, ajoute une résistance de 220 à 330 Ω sur chaque canal si elle n’est pas intégrée et laisse le canal vert libre. Un bouton nu se branche entre `3V3` et D3.

---

## 3. Fichiers du projet

| Fichier | Rôle | À copier sur l'ESP32 ? |
| :--- | :--- | :---: |
| `main.py` | Programme principal qui assemble tous les modules (constantes et boucle `ticks_ms`) | **Oui (obligatoire)** |
| `dht11.py` | Fonctions de lecture du capteur DHT11 | **Oui (obligatoire)** |
| `micro.py` | Mesure RMS et conversion en dBFS ou dB SPL estimés | **Oui (obligatoire)** |
| `led.py` | Fonctions PWM de la LED RGB (dégradé bleu → violet → rouge) | **Oui (obligatoire)** |
| `buzzer.py` | Fonctions de commande et seuils du buzzer actif | **Oui (obligatoire)** |
| `bouton.py` | Lecture du bouton-poussoir avec anti-rebond `ticks_ms()` | **Oui (obligatoire)** |
| `horloge.py` | Connexion Wi-Fi NTP au démarrage et formatage de la date | **Oui (obligatoire)** |
| `lcd.py` | Initialisation, formatage 4×16 et affichage sur l'OLED | **Oui (obligatoire)** |
| `ssd1306.py` | Pilote MicroPython de l'écran OLED SSD1306 | **Oui (obligatoire)** |
| `essais.py` | Tests unitaires séparés pour chaque module | Optionnel (pour tester) |
| `config.py` | Profil de carte, broches, écran et paramètres Wi-Fi locaux | **Oui (obligatoire)** |
| `config.example.py` | Modèle de configuration sans identifiants Wi-Fi | Non |

---

## 4. Configuration et téléversement sur l'ESP32

### Téléversement sur le Nano

Décompresse l’archive, ouvre le dossier dans VS Code et déconnecte le port dans Pymakr. Lance les commandes dans le terminal du Mac, depuis le dossier qui contient `main.py`. Si le port a changé, retrouve celui du Nano avec `mpremote connect list`.

```bash
source "$HOME/.venvs/final-platforme/bin/activate"
mpremote connect /dev/cu.usbmodem101 fs cp bouton.py buzzer.py config.py dht11.py essais.py horloge.py lcd.py led.py main.py micro.py ssd1306.py :/
```

### Afficher la date actuelle à Laval

Au démarrage, le Nano tente de régler son horloge interne par NTP si `WIFI_NOM` et `WIFI_MOT_DE_PASSE` sont renseignés dans `config.py`. Utilise un réseau 2,4 GHz qui a accès à Internet. La conversion de l’UTC vers Laval gère les changements d’heure. Si une tentative NTP échoue, une date déjà réglée reste utilisable.

**Sans Wi-Fi**, règle l’horloge du Nano une fois depuis le Mac. Le préfixe `TZ=UTC` fait envoyer l’heure en UTC. La deuxième commande redémarre le programme.

```bash
TZ=UTC mpremote connect /dev/cu.usbmodem101 rtc --set &&
mpremote connect /dev/cu.usbmodem101 reset
```

La carte affiche ensuite la date sans connexion au Mac tant qu’elle reste alimentée. Après une coupure complète, elle doit retrouver l’heure par NTP ou être réglée de nouveau par USB. Pour conserver l’heure après une coupure sans réseau, il faut une horloge externe avec pile.

Si le terminal signale que `ntptime` est absent, installe-le depuis le Mac avec `mpremote connect /dev/cu.usbmodem101 mip install ntptime`. Garde `config.py` privé si des identifiants Wi-Fi y sont enregistrés.

### Lancer les tests individuels (`essais.py`)
Dans `essais.py`, choisis `ESSAI` parmi `"dht"`, `"micro"`, `"bouton"`, `"bleu"`, `"rouge"`, `"buzzer"` ou `"lcd"`, transfère `essais.py` et `config.py` sur l'ESP32, arrête `main.py` (`Ctrl + C`), puis exécute :
```python
exec(open("/essais.py").read())
```

### Calibrer le micro

1. Mets un sonomètre et le micro côte à côte. Fais jouer un son stable, par exemple à 1 kHz. Choisis la pondération Z ou linéaire si le sonomètre la propose.
2. Ouvre la console MicroPython, arrête la station avec **Ctrl+C**, puis lance `exec(open("micro.py").read())`. Note le **RMS de référence** affiché et la valeur du sonomètre pendant le même son.
3. Entre le couple dans `config.py`. Par exemple, si tu as mesuré un RMS de 120,5 et un niveau de 70,0 dB SPL, utilise `CALIBRATION_BRUIT = (120.5, 70.0)`. Recopie `config.py` sur le Nano et redémarre.
4. Compare les lectures à un deuxième niveau sonore. Le capteur analogique, son gain et sa réponse en fréquence limitent la précision hors des conditions de calibration. L’OLED affiche donc `dB est`.

Sans mesure de référence, garde `CALIBRATION_BRUIT = None`. Les dBFS indiquent le niveau du signal par rapport à l’échelle de l’entrée analogique. Une entrée sans variation affiche `BRUIT: --`.

### Vérifier les capteurs

Au démarrage, vérifie que le scan affiche `0x3c` ou `0x3d`. Si le scan renvoie `[]`, vérifie l’alimentation de l’écran et les quatre connexions. La date et les mesures restent visibles dans la console. Si le DHT11 ne répond pas, vérifie sa connexion sur D2.

---

## 5. Fonctionnement, modes et seuils

### Affichage sur l'écran OLED (4 lignes × 16 caractères)
Exemple d'affichage :
```text
DATE: 08/12/2026
T:23 C  H:45 %
BR: 45.0 dB est
MODE: NORMAL
```
En cas d'erreur de lecture du capteur DHT11, la ligne météo affiche `ERREUR DHT11`, le buzzer reste coupé par sécurité et le programme réessaie automatiquement toutes les **2 secondes** sans bloquer le reste du système.

### Modes du bouton-poussoir
Un appui sur le bouton (anti-rebond de `30 ms` avec `ticks_ms()`) fait basculer entre :
- **Mode normal (`NORMAL` / `ALERTE`)** : affichage actif, LED RGB adaptée à la température, buzzer actif en cas de dépassement de seuil.
- **Mode silencieux (`SILENCE` / `SIL ALERTE`)** : mêmes mesures et affichage de l'état d'alerte, mais **le buzzer reste muet**.

### Seuils utilisés
- **Alerte du buzzer** : `température >= 28 °C` **OU** `humidité > 65 %`.
- **Dégradé progressif de la LED RGB (PWM)** :
  - `0 °C` (ou moins) → **Bleu** (100 % bleu, 0 % rouge)
  - `20 °C` → **Violet** (50 % bleu, 50 % rouge)
  - `40 °C` (ou plus) → **Rouge** (0 % bleu, 100 % rouge)
- **Mesure du bruit**. Valeur efficace (RMS) de 512 échantillons sur A0, après retrait de leur moyenne. Le bruit n’est pas mesuré pendant que le buzzer sonne.

---

## 6. Limites connues

1. **Précision sonore**. Le micro fournit une estimation calibrée à un niveau de référence. Sa réponse en fréquence et sa saturation limitent la précision.
2. **Horloge**. Un réglage Wi-Fi ou USB est requis après une perte complète d’alimentation.
3. **Précision et cadence du DHT11** : le DHT11 mesure à ±2 °C et ±5 % HR environ, avec une limite matérielle d'une lecture toutes les 1 à 2 secondes.
4. **Type de LED RGB** : le code suppose une LED à **anode commune** (`LED_ACTIVE_BAS = True`). Si tu utilises une LED à cathode commune, passe `LED_ACTIVE_BAS = False` en haut de `main.py`.
