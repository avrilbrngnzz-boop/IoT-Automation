
"""
Jeu de réflexe avec un écran LCD, deux LED et un bouton.

Le joueur doit appuyer sur le bouton lorsque la LED verte s'allume.
Son temps de réaction est affiché sur l'écran LCD.
Le meilleur temps est conservé pendant l'exécution.
"""

from machine import I2C, Pin
import time
import random


class SimpleLCD:
    """Pilote permettant de contrôler un écran LCD avec une communication I2C."""

    def __init__(self, i2c, addr=0x27):
        """Initialise l'écran LCD."""
        self.i2c = i2c
        self.addr = addr
        self.backlight = 0x08
        self._init_lcd()

    def _write(self, val):
        """Envoie une valeur à l'écran LCD via I2C."""
        self.i2c.writeto(self.addr, bytes([val | self.backlight]))

    def _pulse(self, val):
        """Génère une impulsion sur la broche Enable de l'écran."""
        self._write(val | 0x04)
        time.sleep_us(50)
        self._write(val & ~0x04)
        time.sleep_us(50)

    def cmd(self, c):
        """Envoie une commande à l'écran LCD."""
        self._write(c & 0xF0)
        self._pulse(c & 0xF0)
        self._write((c << 4) & 0xF0)
        self._pulse((c << 4) & 0xF0)

    def dat(self, d):
        """Envoie un caractère à afficher sur l'écran."""
        self._write((d & 0xF0) | 0x01)
        self._pulse((d & 0xF0) | 0x01)
        self._write(((d << 4) & 0xF0) | 0x01)
        self._pulse(((d << 4) & 0xF0) | 0x01)

    def _init_lcd(self):
        """Initialise et configure l'écran LCD."""
        time.sleep_ms(50)
        for val in [0x30, 0x30, 0x30, 0x20]:
            self._write(val)
            self._pulse(val)
            time.sleep_ms(5)
        for c in [0x28, 0x0C, 0x06, 0x01]:
            self.cmd(c)
            time.sleep_ms(2)

    def clear(self):
        """Efface le contenu de l'écran LCD."""
        self.cmd(0x01)
        time.sleep_ms(2)

    def move_to(self, col, row):
        """Positionne le curseur sur l'écran LCD."""
        offsets = [0x80, 0xC0]
        self.cmd(offsets[row] + col)

    def putstr(self, text):
        """Affiche un texte sur l'écran LCD."""
        for char in text:
            self.dat(ord(char))


def main():
    """Lance le jeu de réflexe et gère les manches successives."""

    # Initialisation de l'écran LCD
    i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)
    lcd = SimpleLCD(i2c, addr=0x27)

    # Configuration des LED et du bouton
    led_verte = Pin(27, Pin.OUT)
    led_rouge = Pin(25, Pin.OUT)
    bouton = Pin(33, Pin.IN, Pin.PULL_UP)

    # Initialisation du meilleur temps
    meilleur_temps = 999999

    lcd.clear()
    lcd.move_to(0, 0)
    lcd.putstr("Jeu de reflexes")
    lcd.move_to(0, 1)
    lcd.putstr("Prepare-toi...")
    time.sleep(2)

    while True:
        led_verte.value(0)
        lcd.clear()
        lcd.move_to(0, 0)
        lcd.putstr("Prepare-toi...")

        # Attente aléatoire avant l'allumage de la LED verte
        attente = random.randint(2000, 5000)
        debut = time.ticks_ms()
        triche = False

        # Vérification que le joueur n'appuie pas trop tôt
        while time.ticks_diff(time.ticks_ms(), debut) < attente:
            if bouton.value() == 0:
                triche = True
                break

        if triche:
            lcd.clear()
            lcd.move_to(0, 0)
            lcd.putstr("Trop tot !")
            lcd.move_to(0, 1)
            lcd.putstr("Perdu !")
            time.sleep(2)
            continue

        # Début de la mesure du temps de réaction
        led_verte.value(1)
        lcd.clear()
        lcd.move_to(0, 0)
        lcd.putstr("APPUIE VITE !")

        t0 = time.ticks_ms()
        while bouton.value() == 1:
            pass

        reaction = time.ticks_diff(time.ticks_ms(), t0)
        led_verte.value(0)

        # Affichage du temps de réaction
        lcd.clear()
        lcd.move_to(0, 0)
        lcd.putstr(f"Temps: {reaction}ms")

        # Vérification du nouveau record
        if reaction < meilleur_temps:
            meilleur_temps = reaction
            lcd.move_to(0, 1)
            lcd.putstr("Nouveau Record!")

            # La LED rouge clignote en cas de nouveau record
            for _ in range(3):
                led_rouge.value(1)
                time.sleep_ms(150)
                led_rouge.value(0)
                time.sleep_ms(150)
        else:
            lcd.move_to(0, 1)
            lcd.putstr(f"Record: {meilleur_temps}ms")

        time.sleep(3)


if __name__ == "__main__":
    main()

