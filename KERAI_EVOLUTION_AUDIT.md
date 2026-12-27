# KerAI : état au regard du cahier des charges (v9)

Limite de l'audit : `memory/`, `memory.html` et `requirements.txt` n'ont pas été fournis.

| Partie | État |
|---|---|
| 1 Moteur pédagogique | Partiel : niveaux, 9 modes. Pas de suivi des compétences ni de révisions automatiques. |
| 2 Matières | Partiel : détection et méthode par matière. Pas de chapitres ni de prérequis. |
| 3 Mémoire | Existante en local, désactivée en ligne. Pas de PostgreSQL. |
| 4 Documents | Partiel : extraction de texte et leçons par parties. Pas d'OCR, de figures ni de références de pages. |
| 5 Exports | Exports existants PDF, DOCX, XLSX, PPTX, non revus. |
| 6 Graphiques | Partiel : 9 types, PNG, SVG, PDF, statistiques de base. Pas d'intégration aux documents, ni corrélation, régression ou fonctions. |
| 7 CodeLab | Partiel : CodeMirror (pas Monaco), sans LSP ni terminal interactif. |
| 8 Projets | Minimal : ajout de fichiers, questions et leçons. |
| 9 Interface | Partiel. |
| 10 Groq / OpenRouter | Fallback et modèle fort. Pas de suivi des quotas. |
| 11 Multimodalité | Dictée et lecture du navigateur. Pas d'analyse d'images. |
| 12 Sécurité | Mot de passe partagé, pas de comptes ni d'isolation par utilisateur. |
| 13 Performance | Mesures dans le terminal pour Ollama seulement. |
