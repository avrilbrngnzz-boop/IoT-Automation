
"""
Programme de détection de mouvement avec un capteur PIR.

Le capteur PIR détecte les mouvements et commande une LED bleue.
La LED s'allume lorsqu'un mouvement est détecté et s'éteint
lorsqu'il n'y a plus de mouvement.
Un délai de 500 ms évite de prendre en compte les changements
d'état trop rapprochés.
"""

import time
from machine import Pin


def main():
    """Initialise le capteur PIR et surveille les mouvements."""

    PIN_PIR = 13
    PIN_LED_BLEU = 26

    pir = Pin(PIN_PIR, Pin.IN, Pin.PULL_DOWN)
    led_bleu = Pin(PIN_LED_BLEU, Pin.OUT)
    led_bleu.value(0)

    print("Calibrage du PIR : 5 secondes sans bouger...")
    time.sleep(5)
    print("Surveillance active")

    dernier_etat = None
    dernier_changement = time.ticks_ms()

    while True:
        etat = pir.value()
        maintenant = time.ticks_ms()

        if etat != dernier_etat and time.ticks_diff(maintenant, dernier_changement) > 500:
            dernier_etat = etat
            dernier_changement = maintenant
            led_bleu.value(1 if etat == 1 else 0)

            if etat == 1:
                print("Mouvement detecte -> LED bleu ON")
            else:
                print("Plus aucun mouvement -> LED bleu OFF")

        time.sleep_ms(100)


if __name__ == "__main__":
    main()

