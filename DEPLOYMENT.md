# Déploiement

## Configuration

Le backend lit sa configuration depuis l'environnement et, en local, `.env`. Variables principales : `LLM_PROVIDER`, `LLM_MODEL`, `OLLAMA_URL`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`, `MEMORY_ENABLED`, `MEMORY_ONLINE`, `KERAI_DB`, `ENABLE_CODE_RUN` et `PORT`.

Ne pas committer `.env`. Les clés API sont à définir dans l'interface secrète de l'hébergeur. Les noms des fournisseurs et valeurs par défaut sont décrits dans `config.py`, `llm_client.py` et `core/fallback.py`.

## Local

Installer les dépendances de `requirements.txt`, configurer un fournisseur IA, puis lancer `python app.py`. L'exécution IDE locale reste désactivée jusqu'à `ENABLE_CODE_RUN=1`.

## Render / serverless

Le code détecte certains environnements serverless et y utilise `/tmp` pour les fichiers temporaires ; l'exécution de code utilise Wandbox. Vérifier la commande de démarrage, la version Python, les variables de fournisseur, les délais de streaming et le stockage avant mise en production. `/tmp` n'est pas persistant ; aucune garantie de persistance SQLite ne doit être supposée.

Ce document ne remplace pas une validation sur le service Render réel : aucun déploiement n'a été exécuté pendant cette tranche.
