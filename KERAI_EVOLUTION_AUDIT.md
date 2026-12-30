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

## Mission globale : phase 1 (audit) et début de la phase 3 (v12)

- Cause du Markdown brut : l'ancien rendu ne gérait ni listes, ni tableaux, ni titres suivis de texte. Corrigé avec marked et DOMPurify (`render.js`).
- Non audité faute de fichiers : `memory/`, `memory.html`, `requirements.txt`.
- Restent : dictée multilingue et voix (phase 3) ; champs de réponse et progression (4) ; filières SupNum (5) ; RAG et mémoire (6) ; projets et Studio (7) ; visualisations (8) ; performances, comptes et sécurité (9) ; documentation et tests complets (10).
- Risques : pas de comptes utilisateurs ni d'isolation ; exécution locale sans bac à sable ; messages d'erreur encore techniques.

## Moteur d'intelligence (v14)

- Faiblesses trouvées : documents tronqués à 8 000 caractères puis oubliés ; aucun calcul ni contrôle réel.
- Fait : découpage par sections, BM25 avec notions liées et reclassement, mémoire des documents de la discussion, calculatrice, contrôle de syntaxe Python, indicateur de transparence.
- Non fait : recherche sémantique (embeddings), OCR, vérification des faits, comparaison de sources, mémoire long terme, jeu d'évaluation du modèle (seule la recherche est testée).
