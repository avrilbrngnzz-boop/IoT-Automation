
"""
Programme de lecture d'un capteur DHT11.

Le capteur mesure la température et l'humidité.
Les valeurs sont vérifiées avant d'être affichées.
Une nouvelle mesure est effectuée toutes les deux secondes.
"""

import time
import dht
from machine import Pin


def main():
    """Initialise le capteur DHT11 et affiche ses mesures en boucle."""

    PIN_DHT = 4  # Mets 4 si le fil bleu est sur GPIO4, ou 26 s'il est sur GPIO26

    capteur = dht.DHT11(Pin(PIN_DHT))

    while True:
        try:
            capteur.measure()
            temp = capteur.temperature()
            hum = capteur.humidity()

            if 0 <= temp <= 50 and 20 <= hum <= 90:
                print(f"Température : {temp} °C | Humidité : {hum} %")
            else:
                print("Valeur DHT11 hors plage ignorée :", temp, hum)

        except OSError as erreur:
            print("Erreur de lecture DHT11 :", erreur)

        time.sleep(2)


if __name__ == "__main__":
    main()

