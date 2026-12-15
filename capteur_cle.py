
"""
Programme de contrôle d'accès avec un lecteur RFID MFRC522.

Le programme lit les badges RFID et vérifie leur identifiant
dans une liste de badges autorisés.

Une LED verte indique un badge accepté et une LED rouge
indique un badge refusé.
"""

import time
from machine import Pin, SPI
from os import uname


class MFRC522:
    """Gère la communication avec le lecteur de badges RFID MFRC522."""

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
        """Initialise les broches et la communication SPI du lecteur RFID."""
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
        """Configure le lecteur RFID et active son antenne."""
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
        """Effectue une réinitialisation du lecteur RFID."""
        self.rst.value(0)
        self._wreg(0x01, self.PCD_RESETPHASE)
        self.rst.value(1)

    def antenna_on(self, on=True):
        """Active ou désactive l'antenne du lecteur RFID."""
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
        """Recherche la présence d'un badge à proximité du lecteur."""
        self._wreg(0x0D, 0x07)
        stat, _, bits = self._tocard(self.PCD_TRANSCEIVE, [req_mode])
        if (stat != self.OK) or (bits != 0x10):
            stat = self.ERR
        return stat

    def anticoll(self):
        """Récupère et vérifie l'identifiant unique du badge RFID."""
        ser_chk = 0
        self._wreg(0x0D, 0x00)
        stat, recv, _ = self._tocard(self.PCD_TRANSCEIVE, [self.PICC_ANTICOLL, 0x20])
        if stat == self.OK and len(recv) == 5:
            for i in range(4):
                ser_chk ^= recv[i]
            if ser_chk != recv[4]:
                stat = self.ERR
        else:
            stat = self.ERR
        return stat, recv


def main():
    """Initialise les LED et le lecteur RFID puis contrôle les badges."""

    led_rouge = Pin(25, Pin.OUT, value=0)
    led_verte = Pin(27, Pin.OUT, value=0)

    # RFID sur broches 18, 23, 19, rst=22, cs=5
    rfid = MFRC522(sck=18, mosi=23, miso=19, rst=22, cs=5)

    # Associez chaque UID autorisé au nom de la personne
    BADGES_AUTORISES = {
        "E5B21C1F": "Toto",
    }

    DUREE_AFFICHAGE = 5.0
    PAUSE_APRES_BADGE = 5.0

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
                    time.sleep(DUREE_AFFICHAGE)
                    led_verte.value(0)
                else:
                    print("-> Badge refuse")
                    led_rouge.value(1)
                    led_verte.value(0)
                    time.sleep(DUREE_AFFICHAGE)
                    led_rouge.value(0)

                # Arret de l'affichage et blocage de nouvelle validation pendant 5s
                print("Pause de 5 secondes avant prochaine lecture...")
                time.sleep(PAUSE_APRES_BADGE)

                print("Pret pour un nouveau badge.")
        time.sleep_ms(200)


if __name__ == "__main__":
    main()

