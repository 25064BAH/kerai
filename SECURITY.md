# Sécurité KerAI

## Protections actuellement visibles

- L'interface sert une liste de fichiers autorisés et ne publie pas directement `.env` ou les modules Python.
- Les demandes de chat sont limitées aux messages récents et le corps HTTP est limité à 10 Mo.
- L'exécution locale de code est désactivée par défaut et exige `ENABLE_CODE_RUN=1` ainsi qu'une origine IDE autorisée.
- La mémoire refuse certains contenus qui ressemblent à des secrets.
- Les erreurs internes sont journalisées avec un identifiant et les détails ne sont plus envoyés dans les routes chat/export.

## Risques et limites à traiter

- Les routes publiques de chat, documents, exports, graphiques, vision et diagnostic n'ont pas d'authentification ni de limite de débit. Une instance exposée publiquement peut être abusée et entraîner des coûts fournisseur.
- CORS est configuré globalement. La protection CORS ne remplace pas l'authentification ni une politique d'origine côté serveur.
- L'exécuteur local lance les compilateurs dans un processus du système sans conteneur ni bac à sable. La limite de temps et le filtrage d'environnement ne garantissent pas l'isolation des fichiers, du réseau ou des ressources. N'exécuter que du code de confiance tant qu'une isolation OS appropriée n'est pas en place.
- Wandbox est un service distant tiers pour l'exécution en ligne ; le code source et l'entrée sont transmis à ce service.
- La mémoire SQLite et les projets locaux ne sont pas séparés par utilisateur.

## Règles opérationnelles

- Garder les clés dans les variables d'environnement du fournisseur d'hébergement, jamais dans le frontend ou le dépôt.
- Utiliser HTTPS et un proxy configuré correctement pour les déploiements publics.
- Examiner les journaux par `request_id` et éviter d'y placer des clés ou des données personnelles inutiles.
- Avant une exposition publique, ajouter identité, autorisation, quotas, protection CSRF adaptée, politique CORS restrictive et bac à sable d'exécution.
