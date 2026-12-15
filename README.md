# IoT-Automation

## Générer la documentation

Installer pdoc dans l'environnement virtuel :

```bash
python -m pip install pdoc
```

Puis générer la documentation HTML depuis n'importe quel dossier :

```bash
python /chemin/vers/IoT-Automation/generer_doc.py
```

Le générateur parcourt automatiquement les fichiers Python à la racine du
projet et écrit les pages dans le dossier `documentation/`. Ouvrez ensuite
`documentation/index.html` dans un navigateur.
