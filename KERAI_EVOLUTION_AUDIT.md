# Audit d'évolution de KerAI

Audit réalisé le 29 décembre 2026 sur le dépôt présent dans le workspace et le brief fourni. Les fichiers de configuration secrets n'ont pas été ouverts. Cet audit décrit les fonctions visibles dans le code ; il ne certifie pas la configuration de production ni les services externes.

## Architecture observée

- Application Flask dans `app.py`, routes réparties sous `api/`.
- Client IA dans `llm_client.py`, prompts et sélection/fallback dans `core/`.
- Conversations conservées dans IndexedDB du navigateur ; mémoire explicite dans SQLite (`memory/`).
- Import de documents en mémoire (`documents/`), génération d'exports, graphiques Matplotlib.
- Studio basé sur CodeMirror ; exécution locale de plusieurs langages et exécution distante via Wandbox selon l'environnement.
- Interface principale dans `index.html`; pages distinctes pour projets, mémoire et IDE.

## État par domaine

| Domaine | État observé | Écart principal |
|---|---|---|
| Pédagogie | Prompt de tutorat, modes pédagogiques, niveau sauvegardé par conversation | Pas de profil personnalisé complet ni de progression durable par compétence ; l'évaluation n'est pas reliée à des réponses structurées dans l'interface |
| Filières SupNum | Détection de matières et méthodes dans `core/subjects.py` | Pas de catalogue de programmes/semestres vérifié et exploitable |
| Conversations | IndexedDB, recherche locale, contexte plafonné côté serveur | Pas de synchronisation multi-appareil, sauvegardes serveur ni mesure du volume sur 100 000 conversations |
| Mémoire | SQLite FTS5 local, liste/édition/suppression et ajout au streaming | Mémoire globale à l'installation, pas d'identité utilisateur ; le chemin non-streaming ne passe pas par l'injection mémoire |
| Documents | Extraction TXT/code/PDF/DOCX/XLSX/PPTX et ZIP ; import dans projets | Pas d'OCR ni de références de page ; limites d'importation et erreurs à durcir |
| Voix | Dictée navigateur FR/EN/AR, synthèse vocale avec choix de voix et contrôles | Dépend du navigateur et des voix locales ; scénarios multilingues et mobile non validés |
| Vision | Route `/api/vision` et module `core/vision.py` présents | Dépend des fournisseurs configurés ; pas de test de bout en bout avec une clé réelle |
| Rendu | KaTeX local, coloration du code, rendu Markdown maison | Avant cette tranche, listes et tableaux Markdown n'étaient pas rendus comme tels |
| IDE | CodeMirror, détection de langage, saisie stdin, aperçu HTML, vérification/exécution | C# coloré seulement ; pas de LSP ni de terminal interactif ; exécution locale non isolée par un bac à sable |
| Projets | Données projet/fichiers stockées dans IndexedDB ; extraction et questions IA | Pas de comptes, partage ni sauvegarde serveur |
| Fournisseurs IA | Ollama, Groq/OpenRouter en fallback et routage de modèle | Pas de suivi fiable des quotas ; disponibilité et coûts dépendent des fournisseurs |
| Sécurité | Liste de fichiers servis, validation partielle, restriction d'origine pour l'IDE local | Pas de comptes/isolation utilisateur ; routes partagées accessibles sans authentification ; limites de débit absentes |
| Exploitation | `/api/health`, journalisation et métriques Ollama | Pas de corrélation généralisée des requêtes ni de supervision de production complète |
| Déploiement | Détection serverless, écritures dans `/tmp`, exécution distante en ligne | Configuration Render et persistance doivent être vérifiées avec le déploiement réel |

## Changements appliqués dans cette première tranche

- Ajout du rendu des tableaux Markdown, listes à puces/numérotées et emphase simple ; tableaux défilants sur petits écrans.
- Ajout des niveaux Automatique, Débutant absolu, Collège, Lycée, L1–L3, Master 1–2, Enseignant et Professionnel aux paramètres et au générateur de documents.
- Renforcement des consignes pédagogiques du modèle pour adapter les prérequis et poser une seule question à la fois en mode Évaluation.
- Injection de la mémoire dans les deux routes de réponse, en streaming et sans streaming.
- Ajout de la signature demandée à la carte d'accueil uniquement.
- Limite de requête Flask fixée à 10 Mo et ajout d'une gestion centralisée des exceptions inattendues avec identifiants de requête ; les erreurs fournisseur et export ne sont plus renvoyées telles quelles au client.
- Ajout de tests de non-divulgation des erreurs du chat.

## Validation

- Avant modifications : `38 passed` avec `python -m pytest -q -p no:cacheprovider`.
- Après modifications : `41 passed` avec la même commande ; `git diff --check` ne signale aucune erreur de patch.
- Aucun test navigateur réel ni appel fournisseur n'a été effectué.

## Suite proposée

1. Vérifier les parcours interface et rendu sur navigateur, y compris tableaux longs et formules.
2. Réduire l'exposition des routes publiques, fixer des limites de taille/débit et revoir les erreurs dans chaque blueprint.
3. Décider d'une isolation d'exécution de code compatible Windows et Render avant d'élargir son usage.
4. Définir un modèle de données utilisateur avant d'ajouter progression pédagogique et mémoire multi-utilisateur.
5. Ajouter les programmes SupNum à partir de documents officiels fournis ou validés, sans inventer les maquettes.
6. Documenter API, données, sécurité, tests, déploiement, performance et guide utilisateur au fil des phases.
