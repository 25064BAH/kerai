# API KerAI

Les routes JSON utilisent les réponses d'erreur `{ "error": "..." }`. Les erreurs internes incluent maintenant un `request_id` à reporter dans les journaux serveur. Les routes partagées ne nécessitent pas de compte.

| Méthode | Route | Usage |
|---|---|---|
| GET | `/api/health` | Version, mode d'hébergement et fournisseur configuré |
| POST | `/api/chat` | Réponse complète ; corps `{ "messages": [{"role":"user|assistant","content":"..."}] }` |
| POST | `/api/chat/stream` | Réponse NDJSON ; lignes `{"t":"..."}`, puis `{"done":true}` |
| POST | `/api/extract` | `multipart/form-data`, un ou plusieurs champs `files`, limite de texte `max` facultative |
| POST | `/api/export` | JSON `{ "format":"pdf|docx|xlsx|pptx", "title":"...", "content":"..." }` |
| GET | `/api/exports/<filename>` | Téléchargement d'un export créé |
| GET/POST/PUT/DELETE | `/api/memory` | Gestion de la mémoire locale, si elle est activée |
| POST | `/api/code/check` ou `/api/code/run` | Vérifier ou exécuter un langage pris en charge |
| GET | `/api/diag` | Diagnostic des fournisseurs configurés |
| POST | `/api/chart` | Générer un graphique ou demander des statistiques |
| POST | `/api/vision` | Analyser une image encodée en data URL base64 |

## Limites connues

La limite Flask de corps de requête est de 10 Mo. L'import impose aussi ses propres limites. `/api/diag` effectue de vrais appels aux fournisseurs configurés. Les réponses de `/api/code/run` peuvent inclure la sortie du programme. Les formats et langages disponibles dépendent des bibliothèques et exécutables installés.
