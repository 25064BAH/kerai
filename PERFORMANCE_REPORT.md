# Mesures KerAI (25/12/2026)

Machine de test Linux (pas votre PC), base SQLite temporaire, un seul utilisateur.

| Opération sur 50 000 souvenirs | Durée (une mesure) |
|---|---|
| Recherche ciblée | 0,8 ms |
| Recherche large | 42,4 ms |
| Page de 100 souvenirs | 1,8 ms |

Non mesuré : 50 000 conversations, accès simultanés, vitesse du modèle, voix.
Relancer : `python -m tests.test_memory`
