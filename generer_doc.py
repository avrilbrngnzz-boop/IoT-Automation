from pathlib import Path
import pdoc
import pdoc_config

fichiers = [
    "lumiere.py",
    "led.py",
    "Jeu_de_vitesse.py",
    "capteur_tmp.py",
    "capteur_cle-ecran.py",
    "lcd.py",
    "temperature.py",
    "capteur_cle.py",
    "capteur_presence.py"
]

pdoc.pdoc(
    *[Path(fichier) for fichier in fichiers],
    output_directory=Path("documentation")
)
