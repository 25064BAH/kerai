# Tests

## Suite automatisée

Depuis la racine du projet :

```powershell
python -m pytest -q -p no:cacheprovider
```

La suite couvre des unités et routes simulées : prompts/langues, contexte, fallback, mémoire, extraction de fichiers, graphiques, vision, routes web, exécution et erreurs. Les appels externes sont généralement simulés ; les tests ne prouvent pas la disponibilité des fournisseurs.

## Parcours manuels encore nécessaires

- Navigateur : tableaux, formules KaTeX, listes, longues réponses, texte arabe et responsive.
- Voix : dictée FR/AR/EN et contrôles de lecture selon le navigateur et les voix disponibles.
- Fournisseurs : vrai chat, streaming, diagnostic et bascule en cas d'indisponibilité.
- Formats : importer PDF/DOCX/XLSX/PPTX et télécharger chaque type d'export.
- IDE : Python, C++, Java, Bash, saisie standard, erreurs et aperçu HTML.
- Hébergement : redémarrage, charge concurrente, limites mémoire et persistance sur Render.

La validation actuelle est `40 passed`. Les parcours manuels et tests de charge restent à faire.
