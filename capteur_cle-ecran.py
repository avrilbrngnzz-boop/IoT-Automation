
"""
Programme de contrôle d'accès avec un lecteur RFID et un écran OLED.

Le programme vérifie les badges présentés devant le lecteur RFID.
Si le badge est autorisé, une LED verte s'allume et le nom de la personne
s'affiche sur l'écran OLED. Sinon, une LED rouge signale le refus d'accès.
"""

import time
from machine import Pin, SPI, SoftI2C
from os import uname


class SSD1306:
    """Pilote permettant de contrôler un écran OLED SSD1306."""

    def __init__(self, width, height, i2c, addr=0x3C):
        """Initialise l'écran OLED et son tampon d'affichage."""
        self.width = width
        self.height = height
        self.i2c = i2c
        self.addr = addr
        self.pages = self.height // 8
        self.buffer = bytearray(self.pages * self.width)
        self._init_display()

    def _cmd(self, cmd):
        """Envoie une commande à l'écran OLED."""
        self.i2c.writeto(self.addr, bytearray([0x00, cmd]))

    def _init_display(self):
        """Configure l'écran OLED."""
        for cmd in (
            0xAE,
            0x20,
            0x00,
            0x40,
            0xA1,
            0xA8,
            self.height - 1,
            0xC8,
            0xD3,
            0x00,
            0xDA,
            0x02 if self.height == 32 else 0x12,
            0x8D,
            0x14,
            0xAF,
        ):
            self._cmd(cmd)
        self.fill(0)
        self.show()

    def fill(self, color):
        """Remplit l'écran avec la couleur indiquée."""
        val = 0xFF if color else 0x00
        for i in range(len(self.buffer)):
            self.buffer[i] = val

    def pixel(self, x, y, color):
        """Modifie la couleur d'un pixel à une position donnée."""
        if 0 <= x < self.width and 0 <= y < self.height:
            page = y // 8
            mask = 1 << (y % 8)
            idx = page * self.width + x
            if color:
                self.buffer[idx] |= mask
            else:
                self.buffer[idx] &= ~mask

    def text(self, string, x, y, color=1):
        """Dessine un texte sur l'écran OLED."""
        font = {
            " ": [0x00, 0x00, 0x00, 0x00, 0x00],
            "!": [0x00, 0x00, 0x5F, 0x00, 0x00],
            ":": [0x00, 0x36, 0x36, 0x00, 0x00],
            "-": [0x08, 0x08, 0x08, 0x08, 0x08],
            ".": [0x00, 0x60, 0x60, 0x00, 0x00],
            "/": [0x20, 0x10, 0x08, 0x04, 0x02],
            "0": [0x3E, 0x51, 0x49, 0x45, 0x3E],
            "1": [0x00, 0x42, 0x7F, 0x40, 0x00],
            "2": [0x42, 0x61, 0x51, 0x49, 0x46],
            "3": [0x21, 0x41, 0x45, 0x4B, 0x31],
            "4": [0x18, 0x14, 0x12, 0x7F, 0x10],
            "5": [0x27, 0x45, 0x45, 0x45, 0x39],
            "6": [0x3C, 0x4A, 0x49, 0x49, 0x30],
            "7": [0x01, 0x71, 0x09, 0x05, 0x03],
            "8": [0x36, 0x49, 0x49, 0x49, 0x36],
            "9": [0x06, 0x49, 0x49, 0x29, 0x1E],
            "A": [0x7E, 0x11, 0x11, 0x11, 0x7E],
            "B": [0x7F, 0x49, 0x49, 0x49, 0x36],
            "C": [0x3E, 0x41, 0x41, 0x41, 0x22],
            "D": [0x7F, 0x41, 0x41, 0x22, 0x1C],
            "E": [0x7F, 0x49, 0x49, 0x49, 0x41],
            "F": [0x7F, 0x09, 0x09, 0x09, 0x01],
            "G": [0x3E, 0x41, 0x49, 0x49, 0x7A],
            "H": [0x7F, 0x08, 0x08, 0x08, 0x7F],
            "I": [0x00, 0x41, 0x7F, 0x41, 0x00],
            "J": [0x20, 0x40, 0x41, 0x3F, 0x01],
            "K": [0x7F, 0x08, 0x14, 0x22, 0x41],
            "L": [0x7F, 0x40, 0x40, 0x40, 0x40],
            "M": [0x7F, 0x02, 0x0C, 0x02, 0x7F],
            "N": [0x7F, 0x04, 0x08, 0x10, 0x7F],
            "O": [0x3E, 0x41, 0x41, 0x41, 0x3E],
            "P": [0x7F, 0x09, 0x09, 0x09, 0x06],
            "Q": [0x3E, 0x41, 0x51, 0x21, 0x5E],
            "R": [0x7F, 0x09, 0x19, 0x29, 0x46],
            "S": [0x46, 0x49, 0x49, 0x49, 0x31],
            "T": [0x01, 0x01, 0x7F, 0x01, 0x01],
            "U": [0x3F, 0x40, 0x40, 0x40, 0x3F],
            "V": [0x1F, 0x20, 0x40, 0x20, 0x1F],
            "W": [0x3F, 0x40, 0x38, 0x40, 0x3F],
            "X": [0x63, 0x14, 0x08, 0x14, 0x63],
            "Y": [0x07, 0x08, 0x70, 0x08, 0x07],
            "Z": [0x61, 0x51, 0x49, 0x45, 0x43],
        }
        up = string.upper()
        for i, ch in enumerate(up):
            glyph = font.get(ch, font[" "])
            cx = x + i * 6
            for col in range(5):
                bits = glyph[col]
                for row in range(7):
                    if bits & (1 << row):
                        self.pixel(cx + col, y + row, color)

    def show(self):
        """Envoie le contenu du tampon vers l'écran OLED."""
        self._cmd(0x21)
        self._cmd(0)
        self._cmd(self.width - 1)
        self._cmd(0x22)
        self._cmd(0)
        self._cmd(self.pages - 1)
        for p in range(self.pages):
            start = p * self.width
            end = start + self.width
            self.i2c.writeto(self.addr, b"\x40" + self.buffer[start:end])


class MFRC522:
    """Pilote permettant de communiquer avec un lecteur RFID MFRC522."""

    OK = 0
    NOTAGERR = 1
    ERR = 2
    REQIDL = 0x26
    REQALL = 0x52
    PICC_ANTICOLL = 0x93
    PCD_IDLE = 0x00
    PCD_TRANSCEIVE = 0x0C
    PCD_RESETPHASE = 0x0F

    def __init__(self, sck, mosi, miso, rst, cs, baudrate=500000):
        """Configure la communication SPI avec le lecteur RFID."""
        self.sck = Pin(sck, Pin.OUT)
        self.mosi = Pin(mosi, Pin.OUT)
        self.miso = Pin(miso, Pin.IN)
        self.rst = Pin(rst, Pin.OUT)
        self.cs = Pin(cs, Pin.OUT)
        self.rst.value(1)
        self.cs.value(1)
        spi_id = 1 if uname()[0] == "esp32" else 0
        self.spi = SPI(
            spi_id,
            baudrate=baudrate,
            polarity=0,
            phase=0,
            sck=self.sck,
            mosi=self.mosi,
            miso=self.miso,
        )
        self.init()

    def _wreg(self, reg, val):
        """Écrit une valeur dans un registre du lecteur RFID."""
        self.cs.value(0)
        self.spi.write(bytearray([(reg << 1) & 0x7E, val]))
        self.cs.value(1)

    def _rreg(self, reg):
        """Lit la valeur d'un registre du lecteur RFID."""
        self.cs.value(0)
        self.spi.write(bytearray([((reg << 1) & 0x7E) | 0x80]))
        val = self.spi.read(1)
        self.cs.value(1)
        return val[0]

    def _sflags(self, reg, mask):
        """Active certains bits d'un registre."""
        self._wreg(reg, self._rreg(reg) | mask)

    def _cflags(self, reg, mask):
        """Désactive certains bits d'un registre."""
        self._wreg(reg, self._rreg(reg) & (~mask))

    def init(self):
        """Initialise le lecteur RFID."""
        self.reset()
        self._wreg(0x2A, 0x8D)
        self._wreg(0x2B, 0x3E)
        self._wreg(0x2D, 30)
        self._wreg(0x2C, 0)
        self._wreg(0x15, 0x40)
        self._wreg(0x11, 0x3D)
        self._wreg(0x26, 0x70)
        self.antenna_on()

    def reset(self):
        """Réinitialise le lecteur RFID."""
        self.rst.value(0)
        self._wreg(0x01, self.PCD_RESETPHASE)
        self.rst.value(1)

    def antenna_on(self, on=True):
        """Active ou désactive l'antenne RFID."""
        if on and not (self._rreg(0x14) & 0x03):
            self._sflags(0x14, 0x03)
        elif not on:
            self._cflags(0x14, 0x03)

    def _tocard(self, cmd, send):
        """Envoie une commande au lecteur et récupère sa réponse."""
        recv = []
        bits = 0
        stat = self.ERR
        wait_irq = 0x30 if cmd == self.PCD_TRANSCEIVE else 0x00
        irq_en = 0x77 if cmd == self.PCD_TRANSCEIVE else 0x00

        self._wreg(0x02, irq_en | 0x80)
        self._cflags(0x04, 0x80)
        self._sflags(0x0A, 0x80)
        self._wreg(0x01, self.PCD_IDLE)

        for c in send:
            self._wreg(0x09, c)

        self._wreg(0x01, cmd)
        if cmd == self.PCD_TRANSCEIVE:
            self._sflags(0x0D, 0x80)

        i = 3000
        while True:
            n = self._rreg(0x04)
            i -= 1
            if not ((i != 0) and not (n & 0x01) and not (n & wait_irq)):
                break

        self._cflags(0x0D, 0x80)

        if i != 0 and (self._rreg(0x06) & 0x1B) == 0x00:
            stat = self.OK
            if cmd == self.PCD_TRANSCEIVE:
                n = self._rreg(0x0A)
                lbits = self._rreg(0x0C) & 0x07
                bits = (n - 1) * 8 + lbits if lbits else n * 8
                n = max(1, min(16, n))
                for _ in range(n):
                    recv.append(self._rreg(0x09))
        return stat, recv, bits

    def request(self, req_mode=REQALL):
        """Recherche un badge RFID à proximité du lecteur."""
        self._wreg(0x0D, 0x07)
        stat, _, bits = self._tocard(self.PCD_TRANSCEIVE, [req_mode])
        if (stat != self.OK) or (bits != 0x10):
            stat = self.ERR
        return stat

    def anticoll(self):
        """Récupère et vérifie l'identifiant du badge RFID."""
        ser_chk = 0
        self._wreg(0x0D, 0x00)
        stat, recv, _ = self._tocard(
            self.PCD_TRANSCEIVE,
            [self.PICC_ANTICOLL, 0x20]
        )
        if stat == self.OK and len(recv) == 5:
            for i in range(4):
                ser_chk ^= recv[i]
            if ser_chk != recv[4]:
                stat = self.ERR
        else:
            stat = self.ERR
        return stat, recv


def afficher_oled(oled, ligne1, ligne2=""):
    """Affiche une ou deux lignes de texte sur l'écran OLED."""
    oled.fill(0)
    oled.text(ligne1, 4, 8)
    if ligne2:
        oled.text(ligne2, 4, 22)
    oled.show()


def main():
    """Lance le contrôle d'accès avec le lecteur RFID."""

    led_rouge = Pin(25, Pin.OUT, value=0)
    led_verte = Pin(27, Pin.OUT, value=0)

    # RFID sur broches 18, 23, 19, rst=4, cs=5
    rfid = MFRC522(sck=18, mosi=23, miso=19, rst=4, cs=5)

    # Ecran OLED sur SCL=22, SDA=21
    i2c = SoftI2C(scl=Pin(22), sda=Pin(21), freq=400000)
    devices = i2c.scan()
    addr_oled = devices[0] if devices else 0x3C
    oled = SSD1306(128, 64, i2c, addr=addr_oled)

    # Associez chaque UID autorisé au nom de la personne
    BADGES_AUTORISES = {
        "E5B21C1F": "Toto",
    }

    DUREE_AFFICHAGE = 5.0  # Reste actif pendant 10 secondes
    PAUSE_APRES_BADGE = 5.0  # Ne relance pas de validation pendant 10 secondes

    afficher_oled(oled, "PRET", "PASSEZ BADGE")
    print("Passez un badge devant le lecteur...")

    while True:
        if rfid.request(rfid.REQALL) == rfid.OK:
            stat, raw_uid = rfid.anticoll()
            if stat == rfid.OK and len(raw_uid) >= 4:
                uid = "".join("{:02X}".format(x) for x in raw_uid[:4])
                print("UID :", uid)

                if uid in BADGES_AUTORISES:
                    nom = BADGES_AUTORISES[uid]
                    print("-> Badge autorise :", nom)
                    led_verte.value(1)
                    led_rouge.value(0)
                    afficher_oled(oled, "BONJOUR", nom)
                    time.sleep(DUREE_AFFICHAGE)
                    led_verte.value(0)
                else:
                    print("-> Badge refuse")
                    led_rouge.value(1)
                    led_verte.value(0)
                    afficher_oled(oled, "ACCES REFUSE", "INCONNU")
                    time.sleep(DUREE_AFFICHAGE)
                    led_rouge.value(0)

                # Arret de l'affichage et blocage de nouvelle validation pendant 5s
                afficher_oled(oled, "PAUSE 5S", "PATIENTEZ")
                print("Pause de 5 secondes avant prochaine lecture...")
                time.sleep(PAUSE_APRES_BADGE)

                afficher_oled(oled, "PRET", "PASSEZ BADGE")
                print("Pret pour un nouveau badge.")
        time.sleep_ms(200)


if __name__ == "__main__":
    main()

