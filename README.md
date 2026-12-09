# Station météorologique intelligente sur ESP32 (MicroPython)

Projet final du cours **420-314 — Automne 2026** (niveau cégep).  
La station mesure en continu la **température**, l'**humidité** et le **niveau sonore estimé (dB)** d'une pièce, affiche ces données avec la **date** et le **mode** sur un écran OLED I²C, adapte la couleur d'une **LED RGB** selon la température et déclenche un **buzzer** lorsque les seuils d'alerte sont dépassés.

---

## 1. Liste des composants

| Composant | Quantité | Rôle dans le projet |
| :--- | :---: | :--- |
| ESP32 (profil `devkit_v1`) | 1 | Microcontrôleur principal (MicroPython, Wi-Fi NTP, ADC1, PWM, I²C) |
| Capteur DHT11 (ex. Keyestudio KS0034) | 1 | Mesure de température (°C) et d'humidité (%) |
| Capteur sonore analogique (microphone) | 1 | Mesure du bruit ambiant sur entrée ADC1 (estimation en dB) |
| Écran OLED I²C SSD1306 (128 × 32 pixels) | 1 | Affiche la date, la température, l'humidité, les dB estimés et le mode |
| LED RGB Keyestudio (anode commune) | 1 | Dégradé progressif PWM : bleu (0 °C) → violet (20 °C) → rouge (40 °C) |
| Buzzer actif | 1 | Alerte sonore si température ≥ 28 °C ou humidité > 65 % |
| Bouton-poussoir | 1 | Alterne entre le mode normal et le mode silencieux (anti-rebond logiciel) |
| Breadboard, fils Dupont et résistances (220 Ω au besoin) | — | Câblage et protection des DEL si non intégrée au module |

---

## 2. Tableau des branchements (correspondant au code final)

> ⚠️ **Important — Écart avec le Livrable 1 initial :**  
> Ce tableau reprend les broches **validées dans le code existant du dépôt** (`devkit_v1`), car plusieurs GPIO du tableau préliminaire du Livrable 1 (GPIO 6 à 11) sont réservés à la mémoire flash interne sur un ESP32 DevKit V1 et GPIO 1 sert à l'USB série (`TX0`). Le canal **rouge** de la LED RGB a été ajouté sur **GPIO 33** (libre et compatible PWM).

| Composant | Broche du composant | GPIO de l'ESP32 | Remarques (résistances, tension 3,3 V, I²C) |
| :--- | :--- | :---: | :--- |
| **DHT11** | `S` (Signal)<br>`V` / `VCC`<br>`G` / `GND` | **GPIO 23**<br>`3V3` (ou `5V`*)<br>`GND` | *⚠️ Module Keyestudio KS0034 spécifié à **5 V** : si alimenté en 5 V, placer un **convertisseur de niveau bidirectionnel** avant `GPIO 23` (les GPIO ESP32 ne tolèrent pas 5 V). À 3,3 V direct, vérifier la stabilité des mesures. |
| **Capteur sonore (micro)** | `S` / `A0` (Signal)<br>`V` / `VCC`<br>`G` / `GND` | **GPIO 34**<br>`3V3`<br>`GND` | **ADC1 obligatoire** (`GPIO 32` à `39`), car l'ADC2 ne fonctionne pas lorsque le Wi-Fi est actif. Alimenter en **3,3 V** pour ne pas dépasser 3,3 V sur l'entrée ADC. |
| **Bouton-poussoir** | `S` (Signal)<br>`V` / `VCC`<br>`G` / `GND` | **GPIO 27**<br>`3V3`<br>`GND` | Configuré en entrée avec `Pin.PULL_DOWN` interne dans le code. Si bouton nu à 2/4 pattes sans module : relier entre `3V3` et `GPIO 27`. |
| **LED RGB (canal bleu)** | `B` (Bleu)<br>`V` (Anode commune) | **GPIO 25**<br>`3V3` | **PWM** à 1000 Hz, **actif à l'état BAS** (`LED_ACTIVE_BAS = True`). Ajouter une résistance de **220 Ω à 330 Ω** sur `B` si le module n'en intègre pas déjà une. |
| **LED RGB (canal rouge)** | `R` (Rouge)<br>`V` (Anode commune) | **GPIO 33**<br>`3V3` | **PWM** à 1000 Hz, **actif à l'état BAS** (`LED_ACTIVE_BAS = True`). Ajouter une résistance de **220 Ω à 330 Ω** sur `R` si non intégrée. Laisser `G` libre. |
| **Buzzer actif** | `S` (Signal)<br>`V` / `VCC`<br>`G` / `GND` | **GPIO 26**<br>`3V3`<br>`GND` | Sortie numérique (`1` = sonne, `0` = coupé). Alimenter en 3,3 V (vérifier que le volume est suffisant). |
| **Écran OLED SSD1306 (128×32)** | `SDA`<br>`SCL`<br>`VCC`<br>`GND` | **GPIO 21**<br>**GPIO 22**<br>`3V3`<br>`GND` | Bus **I²C** à l'adresse `0x3C` (100 kHz). L'OLED SSD1306 est nativement compatible **3,3 V** (aucun convertisseur requis). |

---

## 3. Fichiers du projet

| Fichier | Rôle | À copier sur l'ESP32 ? |
| :--- | :--- | :---: |
| `main.py` | Programme principal qui assemble tous les modules (constantes et boucle `ticks_ms`) | **Oui (obligatoire)** |
| `dht11.py` | Fonctions de lecture du capteur DHT11 | **Oui (obligatoire)** |
| `micro.py` | Fonctions de mesure d'amplitude et conversion en dB estimés | **Oui (obligatoire)** |
| `led.py` | Fonctions PWM de la LED RGB (dégradé bleu → violet → rouge) | **Oui (obligatoire)** |
| `buzzer.py` | Fonctions de commande et seuils du buzzer actif | **Oui (obligatoire)** |
| `bouton.py` | Lecture du bouton-poussoir avec anti-rebond `ticks_ms()` | **Oui (obligatoire)** |
| `horloge.py` | Connexion Wi-Fi NTP au démarrage et formatage de la date | **Oui (obligatoire)** |
| `lcd.py` | Initialisation, formatage 4×16 et affichage sur l'OLED | **Oui (obligatoire)** |
| `ssd1306.py` | Pilote MicroPython de l'écran OLED SSD1306 | **Oui (obligatoire)** |
| `essais.py` | Tests unitaires séparés pour chaque module | Optionnel (pour tester) |
| `config.example.py` | Modèle de configuration pour `essais.py` (à copier en `config.py` en local) | Copier en `config.py` si tu utilises `essais.py` |

---

## 4. Configuration et téléversement sur l'ESP32

### Configuration Wi-Fi et fuseau horaire
Pour des raisons de sécurité, **aucun identifiant Wi-Fi réel n'est enregistré dans le dépôt**.  
Avant de téléverser `main.py` sur ta carte, ouvre `main.py` et modifie les constantes en haut du fichier :

```python
WIFI_NOM = "NOM_DE_TON_WIFI"
WIFI_MOT_DE_PASSE = "TON_MOT_DE_PASSE"
DECALAGE_UTC = -5  # Heure normale de l'Est (Laval/Montréal) ; mettre -4 en heure d'été
```

> Si `WIFI_NOM` reste vide (`""`), ou si la connexion échoue, la station continue de fonctionner normalement mais affiche `WIFI INDISPO` au démarrage puis `DATE: --/--/----`.

### Téléversement (Pymakr dans VS Code ou Thonny)
1. **Débranche l'USB** avant de modifier un fil sur la breadboard, puis rebranche l'ESP32 une fois le câblage vérifié.
2. Ouvre le dossier du projet dans **VS Code (avec Pymakr)** ou **Thonny** (interpréteur configuré sur **MicroPython (ESP32)**).
3. Copie **tous les modules du programme** à la racine de l'ESP32 :
   - `main.py`
   - `dht11.py`, `micro.py`, `led.py`, `buzzer.py`, `bouton.py`, `horloge.py`
   - `lcd.py`, `ssd1306.py`
   *(Si tu veux aussi utiliser `essais.py`, copie `config.example.py` sous le nom `config.py` en local puis transfère `config.py` et `essais.py` sur la carte.)*
4. Redémarre l'ESP32 (bouton `EN` / `RST`) : `main.py` démarre automatiquement.

### Lancer les tests individuels (`essais.py`)
Dans `essais.py`, choisis `ESSAI` parmi `"dht"`, `"micro"`, `"bouton"`, `"bleu"`, `"rouge"`, `"buzzer"` ou `"lcd"`, transfère `essais.py` et `config.py` sur l'ESP32, arrête `main.py` (`Ctrl + C`), puis exécute :
```python
exec(open("/essais.py").read())
```

### Réglages et vérifications après le premier test réel
- **Calibrer le bruit au silence** : exécute `micro.py` seul dans une pièce calme et observe l'amplitude affichée dans la console, puis ajuste `AMPLITUDE_REFERENCE` dans `main.py` à cette valeur pour que le calme affiche environ `40 dB`.
- **Vérifier l'adresse I²C de l'OLED** : si l'écran reste noir, regarde la ligne `Peripheriques I2C trouves` dans la console et mets cette adresse dans `ADRESSE_OLED` en haut de `main.py` (`0x3C` par défaut).
- **Wi-Fi 2,4 GHz et sécurité GitHub** : l'ESP32 ne supporte que le Wi-Fi **2,4 GHz** (sans portail captif). Avant de faire un `git push` sur GitHub, pense à vider `WIFI_NOM` et `WIFI_MOT_DE_PASSE` dans `main.py` pour ne pas publier ton mot de passe, et mets à jour le Livrable 1 avec les broches finales et l'écran OLED.

---

## 5. Fonctionnement, modes et seuils

### Affichage sur l'écran OLED (4 lignes × 16 caractères)
Exemple d'affichage :
```text
DATE: 08/12/2026
T:23 C  H:45 %
BRUIT: 45 dB est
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
- **Mesure du bruit** : moyenne de 4 séries de 50 lectures analogiques sur `GPIO 34`, convertie en dB estimés par formule logarithmique. Les mesures de bruit sont **automatiquement suspendues** pendant que le buzzer sonne (et reprennent 300 ms après son arrêt).

---

## 6. Limites connues

1. **Bruit en dB estimé (non calibré)** : le capteur sonore analogique n'étant pas étalonné avec un sonomètre professionnel, la valeur affichée (`dB est`) reste une **estimation indicative** basée sur des constantes de référence (`AMPLITUDE_REFERENCE = 500`, `DB_REFERENCE = 40`).
2. **Date perdue après coupure d'alimentation** : l'ESP32 ne possède pas de pile de sauvegarde sur son horloge RTC interne. Après une perte de courant, la date revient à `--/--/----` et doit être resynchronisée au démarrage via Wi-Fi (NTP).
3. **Précision et cadence du DHT11** : le DHT11 mesure à ±2 °C et ±5 % HR environ, avec une limite matérielle d'une lecture toutes les 1 à 2 secondes.
4. **Type de LED RGB** : le code suppose une LED à **anode commune** (`LED_ACTIVE_BAS = True`). Si tu utilises une LED à cathode commune, passe `LED_ACTIVE_BAS = False` en haut de `main.py`.
