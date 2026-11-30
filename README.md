# agent-PLU

Agent Mistral (Agents SDK) qui trouve et récupère les documents d'urbanisme **PLU, PLUi, POS et cartes
communales** d'une commune française, à partir du [Géoportail de l'Urbanisme](https://www.geoportail-urbanisme.gouv.fr)
(données publiques, Licence Ouverte 2.0, sans authentification).

## Fonctionnement

1. **`rechercher_commune(nom)`** — résout le nom de commune en code INSEE via [geo.api.gouv.fr](https://geo.api.gouv.fr).
2. **`documents_plu(code_insee)`** — interroge l'API Document du GPU (`/api/document?partition=DU_{insee}`)
   et renvoie toutes les versions publiées, avec :
   - le document **en vigueur** repéré par `en_vigueur=True` (`status=document.production` + `EN_VIGUEUR`),
   - la **fiche** du document : `https://www.geoportail-urbanisme.gouv.fr/document/{id}`,
   - le **ZIP complet au format CNIG** (règlement écrit, plan de zonage, annexes) :
     `https://www.geoportail-urbanisme.gouv.fr/api/document/{id}/download/{archive}.zip`.

Les communes sans document sur le GPU relèvent du RNU (règlement national d'urbanisme) ou ne sont pas
encore numérisées : l'agent le signale et invite à s'adresser à la mairie.

## Structure

```
main.py        Agent et définition des outils (SDK mistralai-agents)
plu_tools.py   Appels API (GPU, geo.api.gouv.fr) — sans dépendance externe
tests/         Tests unitaires des outils (réponses API simulées)
Dockerfile     Image de déploiement Mistral-managed (agents run-worker)
```

## En local

```bash
uv sync
uv run -m unittest discover -s tests -v   # tests des outils
uv run --env-file .env python main.py     # exécution de l'agent (nécessite MISTRAL_API_KEY dans .env)
uv run agents chat                        # conversation dans le terminal
```

## Déploiement Studio

```bash
git push
uv run agents deploy
```

L'agent est enregistré sous le nom `agent-plu` et devient disponible dans
[Vibe Code Web](https://chat.mistral.ai) et par programmation via `agents.Agent.load_from(agent_name="agent-plu")`.

Exemple de question : *« Trouve-moi le PLU en vigueur de Vannes et donne-moi le lien de téléchargement. »*
