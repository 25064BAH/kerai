# Feuille de route KerAI

## Tranche réalisée

- Rendu Markdown enrichi pour tableaux et listes, niveaux pédagogiques supplémentaires, consignes de tutorat et signature d'accueil.
- Erreurs chat/export masquées avec identifiants de requête ; limite générale de corps HTTP ; mémoire utilisée en streaming et en réponse complète.
- Audit et documentation de l'architecture actuelle ; suite automatisée à 40 tests.

## Priorités suivantes

1. Durcir les routes publiques : authentification, limites de débit, taille par route, CORS et politique de fichiers.
2. Isoler l'exécution de code avec une solution compatible avec les plateformes cibles ; documenter le modèle de menace.
3. Concevoir comptes et isolation avant mémoire multi-utilisateur et synchronisation des conversations.
4. Ajouter un véritable flux d'exercices/réponses/corrections et un suivi de compétences durable.
5. Ajouter les maquettes SupNum seulement à partir de sources officielles validées.
6. Améliorer RAG, citations de pages et OCR à partir de besoins et dépendances mesurés.
7. Automatiser les tests navigateur, accessibilité, charge et déploiement.

## À ne pas déclarer terminé

Les tests de bout en bout avec fournisseurs, l'isolation du code, l'authentification, la progression pédagogique, les programmes SupNum, l'OCR et la validation Render restent ouverts.
