# Données et persistance

## Navigateur

- Base IndexedDB `kerai` : conversations et paramètres locaux.
- Base IndexedDB `kerai-projets` : projets et texte extrait des fichiers sélectionnés.
- `localStorage` : préférences d'interface, de thème, de voix et de Studio.

Effacer les données du navigateur peut supprimer ces conversations et projets. Il n'existe pas de synchronisation serveur actuellement.

## Serveur

`memory/store.py` conserve les souvenirs et préférences dans SQLite, par défaut sous `~/.kerai/memory.db`, ou au chemin `KERAI_DB`. La table FTS5 `memories` indexe le texte et conserve catégorie, source et date. `settings` garde le commutateur activé/désactivé.

La mémoire est associée à l'instance, pas à un compte. Ne pas activer une base commune à plusieurs utilisateurs avant d'ajouter une identité et une isolation des données. En serverless, le stockage `/tmp` est éphémère.

## Exports

Les exports sont temporaires : dossier `exports/` en local et `/tmp/exports` en serverless. Aucun archivage ni nettoyage automatique n'est actuellement garanti.
