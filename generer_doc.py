from pathlib import Path

import pdoc
import pdoc_config


racine = Path(__file__).resolve().parent
documentation = racine / "documentation"

modules = sorted(
    chemin
    for chemin in racine.glob("*.py")
    if chemin.name not in {"generer_doc.py", "pdoc_config.py"}
)

pdoc.pdoc(*modules, output_directory=documentation)
