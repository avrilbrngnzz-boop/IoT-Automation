
"""
Programme permettant de contrôler une LED rouge avec un bouton poussoir.

Le programme détecte les appuis et les relâchements du bouton.
À chaque nouvel appui, l'état de la LED change.
"""

import machine
from machine import Pin
import time


def main():
    """Détecte les appuis sur le bouton et change l'état de la LED."""

    # Initialisation du bouton et de la LED
    button = machine.Pin(22, machine.Pin.IN, machine.Pin.PULL_UP)
    led_rouge = Pin(23, Pin.OUT)
    red_state = 0

    while True:
        # Lecture de l'état du bouton pour détecter un changement
        first = button.value()
        time.sleep(0.01)
        second = button.value()

        if first and not second:
            print('Button pressed!')

            # Inversion de l'état de la LED à chaque appui
            if red_state == 0:
                led_rouge.value(1)
                red_state = 1
            else:
                led_rouge.value(0)
                red_state = 0

            time.sleep(0.5)

        # Détection du relâchement du bouton
        elif not first and second:
            print('Button released!')


if __name__ == "__main__":
    main()

