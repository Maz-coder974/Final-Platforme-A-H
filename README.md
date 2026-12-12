# Station météo sur Arduino Nano ESP32

Projet MicroPython pour mesurer la température, l’humidité et le niveau sonore, puis afficher les résultats sur un écran OLED. Les fichiers sont configurés pour démarrer automatiquement lorsque la carte est alimentée.

## Fonctionnement

- Le DHT11 mesure la température et l’humidité toutes les 2 secondes.
- L’écran OLED affiche la date, les mesures, le niveau sonore et le mode.
- La LED RGB change de couleur selon la température.
- Le buzzer sonne en cas d’alerte.
- Le bouton permet d’activer ou de désactiver le buzzer sans arrêter les mesures.

## LED selon la température

Dans [main.py](main.py), les valeurs utilisées pour la couleur sont :

```python
TEMP_LED_MIN = 20
TEMP_LED_MAX = 30
```

- À 20 °C ou moins : la LED est principalement bleue.
- Entre 20 °C et 30 °C : le bleu et le rouge passent progressivement du violet vers le rouge.
- À 30 °C ou plus : la LED est principalement rouge.

La couleur change progressivement grâce à la commande PWM.

## Alarmes du buzzer

Les seuils actuels sont définis dans [main.py](main.py) :

```python
SEUIL_TEMP = 28
SEUIL_HUM = 65
```

Le buzzer sonne lorsque :

- la température est supérieure ou égale à 28 °C; **ou**
- l’humidité est supérieure à 65 %.

Une seule de ces deux conditions suffit pour déclencher l’alerte. La mesure du bruit est suspendue pendant que le buzzer sonne.

Une pression sur le bouton-poussoir active ou désactive le mode silencieux :

- `NORMAL` : l’alerte peut sonner.
- `SILENCE` : l’alerte reste affichée, mais le buzzer ne sonne pas.

## Configuration du Wi-Fi

La carte utilise les paramètres définis dans [config.py](config.py) :

```python
WIFI_NOM = "Ayoub"
WIFI_MOT_DE_PASSE = "Hamza123"
```

Créer un point d’accès Wi-Fi ou utiliser le partage de connexion de l’ordinateur ou du téléphone avec exactement les paramètres suivants :

- Nom du réseau : `Ayoub`
- Mot de passe : `Hamza123`
- Réseau 2,4 GHz recommandé
- Internet disponible pour la synchronisation de la date

Activer le point d’accès avant d’alimenter la carte. Après chaque redémarrage, la carte se connectera automatiquement à ce réseau.

Les identifiants sont déjà configurés dans le projet. Ils peuvent être modifiés dans [config.py](config.py) si le nom du réseau ou son mot de passe change.

## Paramètres modifiables

Les principaux paramètres se trouvent dans [config.py](config.py) :

- nom et mot de passe du Wi-Fi;
- choix de la carte : `nano_esp32` ou `devkit_v1`;
- broches des composants;
- adresse de l’écran OLED;
- activation ou désactivation de l’OLED;
- calibration du niveau sonore.

Les paramètres peuvent être ajustés selon le matériel ou les besoins du projet.

## Installation

1. Installer MicroPython sur l’Arduino Nano ESP32.
2. Vérifier les identifiants Wi-Fi dans [config.py](config.py).
3. Créer le point d’accès `Ayoub` avec le mot de passe `Hamza123`.
4. Activer le point d’accès.
5. Téléverser tous les fichiers du projet sur la carte avec Pymakr ou `mpremote`.
6. Redémarrer la carte.

Les fichiers [boot.py](boot.py) et [main.py](main.py) permettent au programme de démarrer automatiquement.

## Mesures affichées

L’écran OLED affiche :

- la date synchronisée par Wi-Fi;
- la température en degrés Celsius;
- l’humidité en pourcentage;
- le niveau sonore;
- le mode `NORMAL` ou `SILENCE`.

Le bruit est mesuré toutes les 300 ms. Sans calibration, l’écran affiche une valeur relative en dBFS.
