
"""
Programme de détection de luminosité et de commande d'un servomoteur.

Ce programme utilise un capteur LDR pour mesurer la lumière ambiante.
Il calcule un angle entre 0 et 180 degrés et commande un servomoteur.
"""

import time
from machine import ADC, PWM, Pin

LUMIERE_MIN = 2
LUMIERE_MAX = 35
SEUIL_ANGLE = 5


def angle_vers_duty(angle):
    """
    Convertit un angle en valeur de commande PWM pour le servomoteur.

    Paramètre :
        angle : angle souhaité entre 0 et 180 degrés.

    Retour :
        Valeur PWM correspondant à l'angle demandé.
    """
    angle = max(0, min(180, angle))
    impulsion_ms = 0.5 + (angle / 180.0) * 2.0
    return int((impulsion_ms / 20.0) * 65535)


def lire_ldr_moyenne(ldr, n=10):
    """
    Lit plusieurs fois la valeur du capteur LDR et calcule sa moyenne.

    Paramètres :
        ldr : capteur de luminosité.
        n : nombre de mesures à effectuer (10 par défaut).

    Retour :
        Moyenne des mesures du capteur.
    """
    total = 0
    for _ in range(n):
        total += ldr.read_u16()
        time.sleep_ms(5)
    return total // n


def main():
    """Lance la mesure de luminosité et commande le servomoteur."""
    ldr = ADC(Pin(34))
    ldr.atten(ADC.ATTN_11DB)

    servo = PWM(Pin(26), freq=50)
    dernier_angle = None

    while True:
        brut = lire_ldr_moyenne(ldr, 10)
        pourcent = int(brut * 100 / 65535)
        tension = brut * 3.3 / 65535

        if pourcent <= LUMIERE_MIN:
            ratio = 0.0
        elif pourcent >= LUMIERE_MAX:
            ratio = 1.0
        else:
            ratio = (pourcent - LUMIERE_MIN) / (LUMIERE_MAX - LUMIERE_MIN)

        angle = int(ratio * 180)

        if dernier_angle is None or abs(angle - dernier_angle) >= SEUIL_ANGLE:
            servo.duty_u16(angle_vers_duty(angle))
            dernier_angle = angle

        print(
            brut,
            "->",
            pourcent,
            "% |",
            round(tension, 2),
            "V | Angle:",
            dernier_angle,
            "deg",
        )
        time.sleep(0.3)


if __name__ == "__main__":
    main()

