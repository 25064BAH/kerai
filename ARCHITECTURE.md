# Architecture KerAI

## Vue d'ensemble

KerAI est une application Flask avec une interface HTML/JavaScript statique. `app.py` assemble les routes, le client IA, les exports et les modules optionnels. Le frontend principal est `index.html`; `ide.html`, `projets.html` et `memory.html` fournissent des vues dédiées.

```text
navigateur
  ├─ conversations et projets → IndexedDB
  ├─ paramètres et préférences → localStorage
  └─ API HTTP Flask
       ├─ chat → LLMClient → Ollama ou API compatible OpenAI
       ├─ mémoire → SQLite FTS5
       ├─ documents → extraction en mémoire
       ├─ export → PDF / DOCX / XLSX / PPTX
       ├─ graphiques → Matplotlib
       ├─ vision → fournisseurs configurés
       └─ IDE → exécuteur local ou Wandbox en ligne
```

## Modules

- `core/` : prompts, choix du modèle, fallback, contexte, matières et mode en ligne.
- `api/` : routes HTTP pour chat auxiliaire, fichiers, code, diagnostic, vision et graphiques.
- `memory/` : stockage SQLite local et routes de gestion des souvenirs.
- `documents/` : extraction de texte des formats pris en charge.
- `execution/` : lancement local des compilateurs disponibles ; cette exécution n'est pas un bac à sable.
- `charts/`, `exporters.py` : génération de graphiques et documents.

## Limites

Les conversations ne sont pas enregistrées sur le serveur. La mémoire SQLite est installée par instance et n'est pas isolée par compte. Les limites serverless et Render doivent être vérifiées sur le déploiement concerné.
