# Mock Salesloft API Server

Mock server simulant l'API Salesloft v2 pour le challenge IBM Bob, avec des cadences basées sur les produits IBM Data & AI.

## Vue d'ensemble

Ce serveur mock émule les endpoints principaux de l'API Salesloft, permettant de tester l'intégration avec IBM Bob sans nécessiter une instance Salesloft réelle. Il se concentre sur les cadences et les imports de contacts.

## Cadences IBM Data & AI disponibles

Le serveur propose 10 cadences pré-configurées basées sur les produits IBM :

1. **IBM Confluent Kafka** - Enterprise Streaming Platform
2. **IBM DataStax AstraDB** - Cloud-Native Database
3. **IBM watsonx.data** - Lakehouse Architecture
4. **IBM Db2** - Enterprise Database Modernization
5. **IBM Instana** - Observability for Data Pipelines
6. **IBM Cloud Pak for Data** - AI & Analytics Platform
7. **IBM Netezza Performance Server** - Data Warehouse
8. **IBM DataStage** - ETL & Data Integration
9. **IBM Cognos Analytics** - Business Intelligence
10. **IBM Apptio** - FinOps & Cloud Cost Management

## Architecture

- **Framework:** FastAPI (Python)
- **Serveur:** Uvicorn (ASGI)
- **Port:** 8002 (Outlook: 8000, Salesforce: 8001, Salesloft: 8002)
- **Base URL:** `http://127.0.0.1:8002`

## Installation

### Prérequis

- Python 3.10 ou supérieur
- pip

### Installation des dépendances

```bash
pip install -r requirements.txt
```

## Démarrage du serveur

### Méthode 1 : Script de démarrage

```bash
./run.sh
```

### Méthode 2 : Commande directe

```bash
python src/mock_salesloft_api.py
```

### Méthode 3 : Uvicorn direct

```bash
uvicorn src.mock_salesloft_api:app --host 127.0.0.1 --port 8001 --reload
```

Le serveur démarre sur `http://127.0.0.1:8001`

## Endpoints disponibles

### 1. Root & Health

#### `GET /`
Informations sur l'API et liste des endpoints disponibles.

**Exemple de réponse :**
```json
{
  "service": "Mock Salesloft API",
  "version": "v2",
  "description": "IBM Bob Challenge - IBM Data & AI Products Cadences",
  "endpoints": {
    "cadences": "/v2/cadences.json",
    "cadence_imports": "/v2/cadence_imports.json",
    "import_history": "/v2/import_history.json"
  },
  "status": "operational"
}
```

#### `GET /health`
Vérification de l'état du serveur.

### 2. Cadences

#### `GET /v2/cadences.json`
Récupère la liste des cadences actives.

**Paramètres de requête :**
- `per_page` (int, optionnel) : Nombre de résultats par page (défaut: 25)
- `page` (int, optionnel) : Numéro de page (défaut: 1)
- `include_archived` (bool, optionnel) : Inclure les cadences archivées (défaut: false)

**Exemple de requête :**
```bash
curl http://127.0.0.1:8002/v2/cadences.json
```

**Exemple de réponse :**
```json
{
  "metadata": {
    "filtering": {
      "include_archived": false
    },
    "paging": {
      "per_page": 25,
      "current_page": 1,
      "next_page": null,
      "prev_page": null
    },
    "count": 10,
    "total_count": 10
  },
  "data": [
    {
      "id": 1001,
      "name": "IBM Confluent Kafka - Enterprise Streaming Platform",
      "state": "active",
      "tags": ["data-streaming", "kafka", "confluent", "real-time"],
      "people_count": 145,
      "target_daily_people": 20
    }
  ]
}
```

#### `GET /v2/cadences/{cadence_id}.json`
Récupère une cadence spécifique par son ID.

**Exemple de requête :**
```bash
curl http://127.0.0.1:8002/v2/cadences/1001.json
```

### 3. Imports de cadence

#### `POST /v2/cadence_imports.json`
Importe des contacts dans une cadence.

**Payload attendu :**
```json
{
  "cadence_id": 1001,
  "people": [
    {
      "email_address": "john.doe@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "title": "CTO",
      "company": "Example Corp"
    },
    {
      "email_address": "jane.smith@example.com",
      "first_name": "Jane",
      "last_name": "Smith"
    }
  ]
}
```

**Exemple de requête :**
```bash
curl -X POST http://127.0.0.1:8002/v2/cadence_imports.json \
  -H "Content-Type: application/json" \
  -d '{
    "cadence_id": 1001,
    "people": [
      {
        "email_address": "discovered.contact@example.com",
        "first_name": "New",
        "last_name": "Contact"
      }
    ]
  }'
```

**Exemple de réponse :**
```json
{
  "data": {
    "import_id": "imp_20260630154500_1001",
    "cadence_id": 1001,
    "cadence_name": "IBM Confluent Kafka - Enterprise Streaming Platform",
    "people_imported": 1,
    "status": "completed",
    "created_at": "2026-06-30T15:45:00Z"
  }
}
```

### 4. Historique des imports

#### `GET /v2/import_history.json`
Récupère l'historique des imports.

**Paramètres de requête :**
- `cadence_id` (int, optionnel) : Filtrer par ID de cadence

**Exemple de requête :**
```bash
curl http://127.0.0.1:8002/v2/import_history.json?cadence_id=1001
```

#### `DELETE /v2/import_history.json`
Efface l'historique des imports (pour les tests).

**Exemple de requête :**
```bash
curl -X DELETE http://127.0.0.1:8002/v2/import_history.json
```

## Intégration avec IBM Bob

### Configuration de l'environnement

Définir la variable d'environnement pour pointer vers le serveur mock :

```bash
export SALESLOFT_API_BASE_URL=http://127.0.0.1:8002
```

En production, cette variable pointerait vers `https://api.salesloft.com`

### Exemple de code client

```python
import os
import requests

base_url = os.getenv("SALESLOFT_API_BASE_URL", "https://api.salesloft.com")

# 1. Récupérer les cadences
response = requests.get(f"{base_url}/v2/cadences.json")
cadences = response.json().get("data", [])

# 2. Importer un nouveau contact découvert dans un email OOO
import_payload = {
    "cadence_id": cadences[0]["id"],
    "people": [
        {
            "email_address": "discovered.contact@example.com",
            "first_name": "Sarah",
            "last_name": "Jenkins",
            "title": "VP Engineering"
        }
    ]
}

import_response = requests.post(
    f"{base_url}/v2/cadence_imports.json",
    json=import_payload
)

print(f"Import status: {import_response.json()}")
```

## Documentation interactive

Une fois le serveur démarré, accédez à la documentation interactive Swagger UI :

```
http://127.0.0.1:8002/docs
```

Ou à la documentation ReDoc :

```
http://127.0.0.1:8002/redoc
```

## Tests

### Test rapide avec curl

```bash
# Vérifier que le serveur fonctionne
curl http://127.0.0.1:8002/health

# Lister les cadences
curl http://127.0.0.1:8002/v2/cadences.json

# Obtenir une cadence spécifique
curl http://127.0.0.1:8002/v2/cadences/1003.json

# Importer un contact
curl -X POST http://127.0.0.1:8002/v2/cadence_imports.json \
  -H "Content-Type: application/json" \
  -d '{
    "cadence_id": 1003,
    "people": [
      {"email_address": "test@example.com", "first_name": "Test", "last_name": "User"}
    ]
  }'

# Vérifier l'historique
curl http://127.0.0.1:8002/v2/import_history.json
```

### Test avec Python

```python
import requests

base_url = "http://127.0.0.1:8002"

# Test health check
health = requests.get(f"{base_url}/health")
print(f"Health: {health.json()}")

# Test cadences
cadences = requests.get(f"{base_url}/v2/cadences.json")
print(f"Cadences: {cadences.json()['metadata']['count']} found")

# Test import
import_data = {
    "cadence_id": 1001,
    "people": [{"email_address": "test@example.com"}]
}
result = requests.post(f"{base_url}/v2/cadence_imports.json", json=import_data)
print(f"Import result: {result.json()}")
```

## Scénario de démonstration

1. **Démarrer le serveur Outlook** (port 8000)
2. **Démarrer le serveur Salesforce** (port 8001)
3. **Démarrer le serveur Salesloft** (port 8002)
4. **Afficher l'interface utilisateur** montrant la sélection de cadence
5. **Démontrer IBM Bob** :
   - Récupération des emails OOO depuis le serveur Outlook
   - Extraction d'un contact alternatif depuis le corps de l'email
   - Import automatique du nouveau contact dans la cadence Salesloft

## Structure du projet

```
services/salesloft/
├── src/
│   └── mock_salesloft_api.py    # Serveur FastAPI principal
├── requirements.txt              # Dépendances Python
├── run.sh                        # Script de démarrage
└── README.md                     # Cette documentation
```

## Logs

Le serveur affiche des logs détaillés pour chaque requête :

```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8001
INFO:     GET /v2/cadences.json - page=1, per_page=25
INFO:     POST /v2/cadence_imports.json - payload: {...}
INFO:     Successfully imported 1 people to cadence 1001
```

## Dépannage

### Port déjà utilisé

Si le port 8002 est déjà utilisé :

```bash
# Trouver le processus
lsof -i :8002

# Tuer le processus
kill -9 <PID>
```

Ou modifier le port dans `mock_salesloft_api.py` :

```python
uvicorn.run(app, host="127.0.0.1", port=8003)  # Utiliser 8003
```

### Erreur d'import

Si vous obtenez une erreur d'import de modules :

```bash
# Réinstaller les dépendances
pip install -r requirements.txt --force-reinstall
```

## Licence

Ce projet fait partie du challenge IBM Bob et est destiné à des fins de démonstration uniquement.