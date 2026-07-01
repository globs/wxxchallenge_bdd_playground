# Mock Salesforce Contacts API for IBM Bob

API mock du Salesforce REST API avec base de données DuckDB pour le prototypage rapide du workflow IBM Bob.

## 🎯 Objectif

Fournir une API Salesforce simulée qui :
- Parse automatiquement les emails `.eml` pour créer des contacts
- Expose des endpoints Salesforce standard (query SOQL, update)
- Persiste les données dans une base DuckDB locale
- Supporte les opérations de mise à jour de contacts

## 📁 Source des données

Les contacts sont automatiquement créés à partir des emails mockés situés dans :

```
../outlookserver/data/vincent.gautier@ibm.com/ooo_emails/*.eml
```

Le parsing extrait les informations du header `From` de chaque email pour créer des contacts Salesforce avec :
- `FirstName` et `LastName` (parsés depuis le nom de l'expéditeur)
- `Email` (adresse email de l'expéditeur)
- `Title` (généré aléatoirement : Consultant, Director, Manager, etc.)
- `Phone` (numéro factice au format +1-555-XXX-XXXX)
- `Id` (ID Salesforce au format 003XXXXXXXXXXXX)

## 🗄️ Base de données

- **Type** : DuckDB (base analytique moderne et performante)
- **Emplacement** : `data/contacts.duckdb`
- **Persistance** : Les données sont conservées entre les redémarrages
- **Seeding** : Automatique au premier démarrage si la base est vide

## 🚀 Installation

```bash
cd services/isc
python3 -m venv .venv
source .venv/bin/activate  # Sur Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## ▶️ Lancement

### Méthode 1 : Uvicorn direct
```bash
cd services/isc
uvicorn src.mock_salesforce_api:app --reload --port 8001
```

### Méthode 2 : Script Python
```bash
cd services/isc
python src/mock_salesforce_api.py
```

### Méthode 3 : Script shell (si disponible)
```bash
cd services/isc
./run.sh
```

L'API sera accessible sur : **http://127.0.0.1:8001**

## 📡 Endpoints

### 1. Health Check
```http
GET /health
```

**Réponse :**
```json
{
  "status": "ok",
  "database": "connected",
  "contacts_count": 42
}
```

### 2. Query SOQL (Recherche de contacts)
```http
GET /services/data/v58.0/query?q=SELECT Id, FirstName, LastName, Email, Title, Phone FROM Contact WHERE Email = 'john.doe@example.com'
```

**Exemples de requêtes :**

```bash
# Rechercher par email exact
curl "http://127.0.0.1:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact%20WHERE%20Email%20=%20'alan.griffiths@cgi.com'"

# Rechercher par email (LIKE)
curl "http://127.0.0.1:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact%20WHERE%20Email%20LIKE%20'%25@cgi.com'"

# Rechercher par nom
curl "http://127.0.0.1:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact%20WHERE%20LastName%20=%20'Griffiths'"

# Récupérer tous les contacts
curl "http://127.0.0.1:8001/services/data/v58.0/query?q=SELECT%20Id,%20FirstName,%20LastName,%20Email,%20Title,%20Phone%20FROM%20Contact"
```

**Réponse :**
```json
{
  "totalSize": 1,
  "done": true,
  "records": [
    {
      "attributes": {
        "type": "Contact",
        "url": "/services/data/v58.0/sobjects/Contact/003A1B2C3D4E5F6G"
      },
      "Id": "003A1B2C3D4E5F6G",
      "FirstName": "John",
      "LastName": "Doe",
      "Email": "john.doe@example.com",
      "Title": "Director",
      "Phone": "+1-555-123-4567"
    }
  ]
}
```

### 3. Get Contact (Récupérer un contact par ID)
```http
GET /services/data/v58.0/sobjects/Contact/{contact_id}
```

**Exemple :**
```bash
curl "http://127.0.0.1:8001/services/data/v58.0/sobjects/Contact/003A1B2C3D4E5F6G"
```

**Réponse :**
```json
{
  "attributes": {
    "type": "Contact",
    "url": "/services/data/v58.0/sobjects/Contact/003A1B2C3D4E5F6G"
  },
  "Id": "003A1B2C3D4E5F6G",
  "FirstName": "John",
  "LastName": "Doe",
  "Email": "john.doe@example.com",
  "Title": "Director",
  "Phone": "+1-555-123-4567"
}
```

### 4. Update Contact (Mettre à jour un contact)
```http
PATCH /services/data/v58.0/sobjects/Contact/{contact_id}
Content-Type: application/json

{
  "Phone": "+1-555-999-8888",
  "Title": "Senior Director"
}
```

**Exemple :**
```bash
curl -X PATCH "http://127.0.0.1:8001/services/data/v58.0/sobjects/Contact/003A1B2C3D4E5F6G" \
  -H "Content-Type: application/json" \
  -d '{"Phone": "+1-555-999-8888", "Title": "Senior Director"}'
```

**Réponse :** `204 No Content` (succès)

**Champs modifiables :**
- `FirstName`
- `LastName`
- `Email`
- `Title`
- `Phone`

## 🔧 Comportement

### Au démarrage
1. Initialise la base DuckDB (`data/contacts.duckdb`)
2. Crée la table `contacts` si elle n'existe pas
3. Si la base est vide, parse tous les fichiers `.eml` et crée les contacts
4. Déduplique les contacts par email

### Pendant l'exécution
- Les requêtes SOQL sont traduites en SQL DuckDB
- Les mises à jour sont persistées immédiatement
- La base reste cohérente entre les redémarrages

### Gestion des erreurs
- `404 Not Found` : Contact inexistant
- `500 Internal Server Error` : Erreur de base de données

## 📊 Schéma de la base de données

```sql
CREATE TABLE contacts (
    Id VARCHAR PRIMARY KEY,              -- Format Salesforce: 003XXXXXXXXXXXX
    FirstName VARCHAR,                   -- Prénom du contact
    LastName VARCHAR NOT NULL,           -- Nom du contact (requis)
    Email VARCHAR UNIQUE NOT NULL,       -- Email (unique, requis)
    Title VARCHAR,                       -- Titre professionnel
    Phone VARCHAR,                       -- Numéro de téléphone
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_contacts_email ON contacts(Email);
```

## 🧪 Tests rapides

```bash
# 1. Vérifier que l'API fonctionne
curl http://127.0.0.1:8001/health

# 2. Lister tous les contacts
curl "http://127.0.0.1:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact" | jq

# 3. Rechercher un contact spécifique
curl "http://127.0.0.1:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact%20WHERE%20Email%20LIKE%20'%25@cgi.com'" | jq

# 4. Récupérer un contact par ID (remplacer {ID} par un vrai ID)
curl "http://127.0.0.1:8001/services/data/v58.0/sobjects/Contact/{ID}" | jq

# 5. Mettre à jour un contact (remplacer {ID} par un vrai ID)
curl -X PATCH "http://127.0.0.1:8001/services/data/v58.0/sobjects/Contact/{ID}" \
  -H "Content-Type: application/json" \
  -d '{"Title": "VP Engineering"}'
```

## 🔄 Réinitialiser la base de données

Pour repartir de zéro :

```bash
rm data/contacts.duckdb
# Redémarrer l'API - elle recréera la base et reparsera les emails
```

## 📝 Mapping des champs

| Champ Salesforce | Type | Description | Source |
|-----------------|------|-------------|--------|
| `Id` | VARCHAR | Identifiant unique Salesforce | Généré (003XXXXXXXXXXXX) |
| `FirstName` | VARCHAR | Prénom | Parsé depuis header From |
| `LastName` | VARCHAR | Nom (requis) | Parsé depuis header From |
| `Email` | VARCHAR | Email (unique, requis) | Extrait du header From |
| `Title` | VARCHAR | Titre professionnel | Généré aléatoirement |
| `Phone` | VARCHAR | Téléphone | Généré (+1-555-XXX-XXXX) |

## 🐛 Dépannage

### L'API ne démarre pas
- Vérifier que le port 8001 est libre : `lsof -i :8001`
- Vérifier l'installation des dépendances : `pip list | grep -E "fastapi|uvicorn|duckdb"`

### Aucun contact dans la base
- Vérifier que le répertoire des emails existe : `ls ../outlookserver/data/vincent.gautier@ibm.com/ooo_emails/`
- Consulter les logs au démarrage de l'API

### Erreur de requête SOQL
- Les requêtes SOQL sont simplifiées et traduites en SQL
- Utiliser des requêtes SQL standard pour plus de fiabilité

## 🏗️ Architecture

```
services/isc/
├── src/
│   └── mock_salesforce_api.py    # API FastAPI + logique DuckDB
├── data/
│   └── contacts.duckdb            # Base de données (auto-créée)
├── requirements.txt               # Dépendances Python
├── README.md                      # Cette documentation
└── run.sh                         # Script de lancement (optionnel)
```

## 🔗 Intégration avec IBM Bob

Cette API mock est conçue pour être utilisée par l'agent IBM Bob pour :
1. Rechercher des contacts à partir d'emails OOO/bounces
2. Enrichir les informations de contact
3. Mettre à jour les données Salesforce

**Exemple de workflow :**
1. Bob reçoit un email OOO de `john.doe@example.com`
2. Bob interroge l'API : `GET /query?q=...WHERE Email = 'john.doe@example.com'`
3. Bob récupère l'ID du contact
4. Bob met à jour le contact : `PATCH /sobjects/Contact/{id}` avec les nouvelles infos

---

**Made with ❤️ for IBM Bob prototyping**