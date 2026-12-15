
"""
Programme de commande d'un écran LCD avec une communication I2C.

Ce programme utilise la bibliothèque machine de MicroPython
pour communiquer avec un écran LCD via un module I2C.

La classe SimpleLCD permet d'initialiser l'écran, d'effacer
son contenu, de positionner le curseur et d'afficher du texte.
"""

from machine import I2C, Pin
import time

# --- Mini-pilote intégré pour l'écran LCD I2C ---
class SimpleLCD:
    """
    Pilote simple permettant de contrôler un écran LCD via I2C.

    Attributs :
        i2c : interface de communication I2C.
        addr : adresse I2C de l'écran LCD.
        backlight : état du rétroéclairage.
    """

    def __init__(self, i2c, addr=0x27):
        """
        Initialise l'écran LCD.

        Paramètres :
            i2c : interface de communication I2C.
            addr : adresse I2C de l'écran (0x27 par défaut).
        """
        self.i2c = i2c
        self.addr = addr
        self.backlight = 0x08  # Rétroéclairage allumé
        self._init_lcd()

    def _write(self, val):
        """Envoie une valeur à l'écran LCD via I2C."""
        self.i2c.writeto(self.addr, bytes([val | self.backlight]))

    def _pulse(self, val):
        """Génère une impulsion sur la broche Enable de l'écran."""
        self._write(val | 0x04)  # E=1
        time.sleep_us(50)
        self._write(val & ~0x04) # E=0
        time.sleep_us(50)

    def cmd(self, c):
        """
        Envoie une commande à l'écran LCD.

        Paramètre :
            c : code de la commande à envoyer.
        """
        self._write((c & 0xF0))
        self._pulse(c & 0xF0)
        self._write((c << 4) & 0xF0)
        self._pulse((c << 4) & 0xF0)

    def dat(self, d):
        """
        Envoie un caractère à afficher sur l'écran.

        Paramètre :
            d : code du caractère à envoyer.
        """
        self._write((d & 0xF0) | 0x01)  # RS=1
        self._pulse((d & 0xF0) | 0x01)
        self._write(((d << 4) & 0xF0) | 0x01)
        self._pulse(((d << 4) & 0xF0) | 0x01)

    def _init_lcd(self):
        """Initialise l'écran LCD et configure son mode de fonctionnement."""
        time.sleep_ms(50)
        for val in [0x30, 0x30, 0x30, 0x20]:
            self._write(val)
            self._pulse(val)
            time.sleep_ms(5)
        for c in [0x28, 0x0C, 0x06, 0x01]:
            self.cmd(c)
            time.sleep_ms(2)

    def clear(self):
        """Efface le contenu affiché sur l'écran LCD."""
        self.cmd(0x01)
        time.sleep_ms(2)

    def move_to(self, col, row):
        """
        Positionne le curseur sur l'écran LCD.

        Paramètres :
            col : numéro de la colonne.
            row : numéro de la ligne.
        """
        offsets = [0x80, 0xC0]
        self.cmd(offsets[row] + col)

    def putstr(self, text):
        """
        Affiche une chaîne de caractères sur l'écran LCD.

        Paramètre :
            text : texte à afficher.
        """
        for char in text:
            self.dat(ord(char))


def main():
    """Initialise l'écran LCD et affiche un texte."""

    i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=400000)

    lcd = SimpleLCD(i2c, addr=0x27)

    # 3. Affichage du texte
    lcd.clear()
    lcd.move_to(0, 0)
    lcd.putstr("Un seul fichier!")
    lcd.move_to(0, 1)
    lcd.putstr("MicroPython Top")


if __name__ == "__main__":
    main()

