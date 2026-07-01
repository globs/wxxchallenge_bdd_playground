# IBM Bob - Mock Services pour Prototypage Agentic Workflow

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.116+-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-IBM-blue.svg)](LICENSE)

Services mock pour le prototypage rapide de l'agent IBM Bob, incluant des APIs simulées pour Microsoft Graph (Outlook), Salesforce, Salesloft, et un frontend complet pour le groom des contacts de campagne.

## 📋 Table des Matières

- [Vue d'ensemble](#vue-densemble)
- [Prérequis](#prérequis)
- [Installation](#installation)
- [Configuration](#configuration)
- [Démarrage Rapide](#démarrage-rapide)
- [Services Disponibles](#services-disponibles)
- [Modes de Déploiement](#modes-de-déploiement)
- [API Endpoints](#api-endpoints)
- [Documentation](#documentation)
- [Dépannage](#dépannage)
- [Contribution](#contribution)

## 🎯 Vue d'ensemble

Ce projet fournit une solution complète pour le groom des contacts de campagne Salesloft :

1. **Microsoft Graph API** (Outlook Server) - Port 8000
   - Simulation de l'endpoint `/v1.0/me/messages`
   - Parsing de fichiers `.eml` réels
   - Catégorisation automatique (OOO, bounces, etc.)

2. **Salesforce REST API** (ISC) - Port 8001
   - Simulation des endpoints Salesforce standard
   - Base de données DuckDB avec 174+ contacts
   - Seeding automatique depuis les emails
   - Support des requêtes SOQL et mises à jour

3. **Salesloft API** - Port 8002
   - Simulation de l'API Salesloft v2
   - 10 cadences IBM Data & AI products
   - Gestion des imports de contacts

4. **AI Processing Server** - Port 8003
   - Vérification de qualité des contacts
   - Extraction d'informations OOO
   - Génération d'emails personnalisés
   - Traitement par lot

5. **Frontend Web** - Port 8080
   - Interface utilisateur complète
   - Workflow en 3 étapes (Cadence → Territoire → Contacts)
   - Actions AI en temps réel
   - Design moderne et responsive

### Cas d'Usage

- Maximiser la performance des campagnes Salesloft
- Vérifier la qualité des données contacts
- Extraire les informations d'absence (OOO)
- Générer des emails personnalisés
- Prototypage d'agents IA (IBM Bob)
- Démonstrations et POCs

## 🔧 Prérequis

### Obligatoire

- **Python 3.12+** : [Télécharger Python](https://www.python.org/downloads/)
- **Git** : Pour cloner le repository

### Optionnel (pour Docker)

- **Docker Desktop** : [Télécharger Docker](https://www.docker.com/products/docker-desktop/)
- **Docker Compose** : Inclus avec Docker Desktop

### Vérification

```bash
# Vérifier Python
python3 --version  # Doit afficher 3.12 ou supérieur

# Vérifier Git
git --version

# Vérifier Docker (optionnel)
docker --version
docker compose version
```

## 📥 Installation

### 1. Cloner le Repository

```bash
git clone https://github.com/votre-org/wxchallengebdd.git
cd wxchallengebdd
```

### 2. Structure du Projet

```
wxchallengebdd/
├── services/
│   ├── outlookserver/      # Microsoft Graph API Mock (Port 8000)
│   ├── isc/                # Salesforce API Mock (Port 8001)
│   ├── salesloft/          # Salesloft API Mock (Port 8002)
│   ├── ai_processing/      # AI Processing Server (Port 8003)
│   └── frontend/           # Frontend Web App (Port 8080)
├── deployment/             # Configuration Docker
├── management/             # Scripts de gestion
├── docs/                   # Documentation
└── conf/                   # Configuration
```

### 3. Installation des Dépendances

#### Option A : Mode Docker (Recommandé)

Aucune installation Python nécessaire, Docker gère tout.

```bash
# Les images seront construites au premier démarrage
cd management
./start_all_services_containers.sh
```

#### Option B : Mode Processus Local

Les environnements virtuels seront créés automatiquement au premier démarrage.

```bash
cd management
./start_all_services_processes.sh
```

Ou manuellement pour chaque service :

```bash
# Outlook Server
cd services/outlookserver
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# ISC (Salesforce)
cd ../isc
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## ⚙️ Configuration

### Variables d'Environnement

Actuellement, les services utilisent des configurations par défaut. Aucune variable d'environnement n'est requise pour le fonctionnement de base.

**Variables disponibles** (optionnelles) :

| Variable | Description | Défaut |
|----------|-------------|--------|
| `PYTHONUNBUFFERED` | Logs en temps réel | `1` |

### Fichiers de Configuration

- `conf/app.env` : Configuration globale de l'application (à venir)
- `deployment/docker-compose.yml` : Configuration Docker
- `services/*/requirements.txt` : Dépendances Python

### Données

Les services utilisent des données mockées situées dans :

```
services/outlookserver/data/vincent.gautier@ibm.com/ooo_emails/
```

Ces fichiers `.eml` sont automatiquement parsés pour :
- Fournir des messages à l'API Outlook
- Créer des contacts dans la base Salesforce

## 🚀 Démarrage Rapide

### Méthode Recommandée : Tous les Services avec Frontend

```bash
# Démarrer tous les services (backend + frontend)
cd management
./start_all_with_frontend.sh

# Les services seront disponibles sur :
# - Frontend:        http://localhost:8080  ← Ouvrir dans le navigateur
# - Outlook Server:  http://localhost:8000
# - Salesforce API:  http://localhost:8001
# - Salesloft API:   http://localhost:8002
# - AI Processing:   http://localhost:8003

# Arrêter tous les services
./stop_all_with_frontend.sh
```

### Méthode 1 : Docker (Backend uniquement)

```bash
# Démarrer les services backend
cd management
./start_all_services_containers.sh

# Arrêter les services
./stop_all_services_containers.sh
```

### Méthode 2 : Processus Local (Backend uniquement)

```bash
# Démarrer les services backend
cd management
./start_all_services_processes.sh

# Voir les logs
tail -f ../.logs/outlookserver.log
tail -f ../.logs/isc.log

# Arrêter les services
./stop_all_services_processes.sh
```

### Test Rapide

```bash
# Health checks
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health
curl http://localhost:8080/health

# Tester l'application complète
open http://localhost:8080
```

## 🌐 Services Disponibles

### 1. Frontend Web Application ⭐

**Port** : 8080
**URL** : `http://localhost:8080`

**Fonctionnalités** :
- Interface utilisateur complète pour le groom des contacts
- Workflow en 3 étapes : Cadence → Territoire → Contacts
- Actions AI en temps réel (qualité, OOO, email)
- Design moderne et responsive
- Traitement par lot de contacts

**Documentation** : [services/frontend/README.md](services/frontend/README.md)

### 2. Outlook Server (Microsoft Graph API Mock)

**Port** : 8000
**Base URL** : `http://localhost:8000`

**Fonctionnalités** :
- Simulation de l'API Microsoft Graph
- Parsing de fichiers `.eml` réels
- Catégorisation automatique des messages
- Support de la pagination

**Documentation** : [services/outlookserver/README.md](services/outlookserver/README.md)

### 3. ISC (Salesforce API Mock)

**Port** : 8001
**Base URL** : `http://localhost:8001`

**Fonctionnalités** :
- Simulation de l'API Salesforce REST
- Base DuckDB avec 174+ contacts
- Requêtes SOQL simplifiées
- Mises à jour de contacts (PATCH)
- Persistance des données

**Documentation** :
- [services/isc/README.md](services/isc/README.md)
- [services/isc/TESTS.md](services/isc/TESTS.md)

### 4. Salesloft API Mock

**Port** : 8002
**Base URL** : `http://localhost:8002`

**Fonctionnalités** :
- Simulation de l'API Salesloft v2
- 10 cadences IBM Data & AI products
- Gestion des imports de contacts
- Historique des imports

**Documentation** : [services/salesloft/README.md](services/salesloft/README.md)

### 5. AI Processing Server

**Port** : 8003
**Base URL** : `http://localhost:8003`

**Fonctionnalités** :
- Vérification de qualité des contacts
- Extraction d'informations OOO
- Génération d'emails personnalisés
- Traitement par lot

**Documentation** : [services/ai_processing/README.md](services/ai_processing/README.md)

## 🔌 API Endpoints

### Outlook Server (Port 8000)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/v1.0/me/messages` | Liste des messages |
| GET | `/v1.0/me/messages?$top=N&$skip=M` | Messages avec pagination |

**Exemple** :
```bash
curl "http://localhost:8000/v1.0/me/messages?\$top=10" | jq
```

### Salesforce API (Port 8001)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/health` | Health check avec compteur de contacts |
| GET | `/services/data/v58.0/query?q=SOQL` | Requête SOQL |
| GET | `/services/data/v58.0/sobjects/Contact/{id}` | Récupérer un contact |
| PATCH | `/services/data/v58.0/sobjects/Contact/{id}` | Mettre à jour un contact |

**Exemples** :

```bash
# Tous les contacts
curl "http://localhost:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact" | jq

# Recherche par email
curl "http://localhost:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact%20WHERE%20Email%20LIKE%20'%25@ibm.com'" | jq

# Récupérer un contact
curl "http://localhost:8001/services/data/v58.0/sobjects/Contact/003ABC123" | jq

# Mettre à jour un contact
curl -X PATCH "http://localhost:8001/services/data/v58.0/sobjects/Contact/003ABC123" \
  -H "Content-Type: application/json" \
  -d '{"Title": "VP Engineering", "Phone": "+1-555-999-8888"}'
```

## 🐳 Modes de Déploiement

### Mode Docker

**Avantages** :
- ✅ Isolation complète
- ✅ Pas de configuration Python locale
- ✅ Reproductible
- ✅ Production-ready

**Commandes** :
```bash
cd management
./start_all_services_containers.sh  # Démarrer
./stop_all_services_containers.sh   # Arrêter

# Voir les logs
docker compose -f ../deployment/docker-compose.yml logs -f

# Reconstruire les images
docker compose -f ../deployment/docker-compose.yml build --no-cache
```

### Mode Processus Local

**Avantages** :
- ✅ Développement rapide
- ✅ Debugging facile
- ✅ Pas besoin de Docker
- ✅ Accès direct aux logs

**Commandes** :
```bash
cd management
./start_all_services_processes.sh  # Démarrer
./stop_all_services_processes.sh   # Arrêter

# Voir les logs
tail -f ../.logs/outlookserver.log
tail -f ../.logs/isc.log
```

### Comparaison

| Critère | Docker | Processus Local |
|---------|--------|-----------------|
| Installation | Docker requis | Python 3.12+ requis |
| Démarrage | ~30s (build initial) | ~10s |
| Isolation | Complète | Partielle |
| Debugging | Logs Docker | Logs directs |
| Production | ✅ Recommandé | ❌ Dev uniquement |

## 📚 Documentation

### Documentation Principale

- **[deployment/README.md](deployment/README.md)** : Guide complet de déploiement
- **[services/outlookserver/README.md](services/outlookserver/README.md)** : API Outlook
- **[services/isc/README.md](services/isc/README.md)** : API Salesforce
- **[services/isc/TESTS.md](services/isc/TESTS.md)** : Tests et validation

### Spécifications

- **[docs/spec/30-06-2026-mockup-outlook-api.md](docs/spec/30-06-2026-mockup-outlook-api.md)** : Spec Outlook
- **[docs/spec/30-06-2026-mockup-salesforce-api.md](docs/spec/30-06-2026-mockup-salesforce-api.md)** : Spec Salesforce

## 🐛 Dépannage

### Problème : Port déjà utilisé

```bash
# Trouver le processus utilisant le port
lsof -i :8000
lsof -i :8001

# Tuer le processus
kill -9 <PID>
```

### Problème : Services ne démarrent pas (Docker)

```bash
# Voir les logs détaillés
docker compose -f deployment/docker-compose.yml logs

# Reconstruire sans cache
docker compose -f deployment/docker-compose.yml build --no-cache
docker compose -f deployment/docker-compose.yml up -d
```

### Problème : Services ne démarrent pas (Processus)

```bash
# Vérifier les logs
cat .logs/outlookserver.log
cat .logs/isc.log

# Supprimer les environnements virtuels et recommencer
rm -rf services/outlookserver/.venv
rm -rf services/isc/.venv
cd management && ./start_all_services_processes.sh
```

### Problème : Base de données corrompue

```bash
# Mode Docker
docker compose -f deployment/docker-compose.yml down -v
docker compose -f deployment/docker-compose.yml up -d

# Mode Processus
rm -f services/isc/data/contacts.duckdb
cd management && ./start_all_services_processes.sh
```

### Problème : Dépendances manquantes

```bash
# Réinstaller les dépendances
cd services/outlookserver
source .venv/bin/activate
pip install --upgrade -r requirements.txt

cd ../isc
source .venv/bin/activate
pip install --upgrade -r requirements.txt
```

## 🔒 Sécurité

⚠️ **IMPORTANT** : Ces services sont des mocks pour le développement local uniquement.

**Ne PAS utiliser en production** :
- ❌ Pas d'authentification
- ❌ Pas de chiffrement
- ❌ Pas de validation des entrées
- ❌ Données de test uniquement

**Pour la production** :
- ✅ Implémenter OAuth2/JWT
- ✅ Utiliser HTTPS/TLS
- ✅ Ajouter la validation des entrées
- ✅ Implémenter le rate limiting
- ✅ Utiliser une vraie base de données
- ✅ Ajouter le monitoring et les alertes

## 📊 Statistiques du Projet

- **Services** : 2 APIs mock complètes
- **Contacts Salesforce** : 174+ contacts
- **Emails mockés** : ~150 fichiers `.eml`
- **Lignes de code** : ~1500 lignes
- **Documentation** : ~1500 lignes
- **Tests** : Validés et documentés

## 🤝 Contribution

### Workflow de Contribution

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

### Standards de Code

- Python : PEP 8
- Type hints obligatoires
- Docstrings pour les fonctions publiques
- Tests pour les nouvelles fonctionnalités

## 📝 Changelog

### Version 1.0.0 (2026-06-30)

- ✅ API Mock Microsoft Graph (Outlook)
- ✅ API Mock Salesforce avec DuckDB
- ✅ Containerisation Docker
- ✅ Scripts de management
- ✅ Documentation complète
- ✅ 174 contacts de test

## 📄 License

Ce projet est sous licence IBM. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 👥 Auteurs

- **IBM Bob Team** - Prototypage initial

## 🙏 Remerciements

- FastAPI pour le framework web
- DuckDB pour la base de données analytique
- Docker pour la containerisation
- Python community

## 📞 Support

Pour toute question ou problème :

1. Consulter la [documentation](#documentation)
2. Vérifier les [issues GitHub](https://github.com/votre-org/wxchallengebdd/issues)
3. Créer une nouvelle issue si nécessaire

---

**Made with ❤️ for IBM Bob prototyping**

🚀 **Quick Start** : `cd management && ./start_all_services_containers.sh`