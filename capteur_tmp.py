
"""
Programme de mesure de température et d'humidité avec un capteur DHT22.

Le programme mesure régulièrement la température et l'humidité,
puis affiche les résultats dans la console.
"""

from machine import Pin
import dht
import time


def main():
    """Effectue et affiche les mesures du capteur DHT22."""

    capteur = dht.DHT22(Pin(4))

    while True:
        try:
            capteur.measure()
            print("T =", capteur.temperature(), "C  H =", capteur.humidity(), "%")
        except OSError as erreur:
            print("Erreur de lecture du DHT :", erreur)

        time.sleep(2)


if __name__ == "__main__":
    main()

