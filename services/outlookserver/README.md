# Outlook Mock Graph Server

Mock local du endpoint Microsoft Graph `GET /v1.0/me/messages`.

## Source des données

Les emails mockés sont lus directement depuis :

`outlookserver/data/vincent.gautier@ibm.com/ooo_emails`

Aucune copie vers `src` n'est nécessaire.

## Installation

```bash
cd outlookserver
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Lancement

```bash
cd outlookserver
uvicorn src.mock_graph_api:app --reload
```

## Endpoints

- `GET /health`
- `GET /v1.0/me/messages`
- `GET /v1.0/me/messages?$top=20&$skip=0`

## Comportement

- Parse tous les fichiers `.eml` du répertoire de données
- Expose une réponse compatible avec la structure Graph `value: []`
- Supporte une pagination simple via `$top` et `$skip`
- Classe les messages avec une catégorie simple :
  - `automatic_reply`
  - `bounce`
  - `auto_generated`
  - `message`