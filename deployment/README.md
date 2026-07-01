# Déploiement des Services IBM Bob

Ce répertoire contient les fichiers de configuration pour déployer les services mock IBM Bob en mode Docker ou en mode processus local.

## 📦 Services Disponibles

1. **Outlook Server** (Microsoft Graph API Mock)
   - Port: 8000
   - Service: `outlookserver`
   - API: Microsoft Graph `/v1.0/me/messages`

2. **ISC** (Salesforce API Mock)
   - Port: 8001
   - Service: `isc`
   - API: Salesforce REST API `/services/data/v58.0/`

## 🐳 Déploiement Docker (Recommandé)

### Prérequis
- Docker Desktop installé
- Docker Compose disponible

### Démarrage

```bash
# Depuis le répertoire racine du projet
cd management
./start_all_services_containers.sh
```

Le script va :
1. Construire les images Docker
2. Démarrer les conteneurs
3. Vérifier la santé des services
4. Afficher les URLs d'accès

### Arrêt

```bash
cd management
./stop_all_services_containers.sh
```

### Commandes Docker Utiles

```bash
# Voir les logs en temps réel
docker compose -f deployment/docker-compose.yml logs -f

# Voir les logs d'un service spécifique
docker compose -f deployment/docker-compose.yml logs -f outlookserver
docker compose -f deployment/docker-compose.yml logs -f isc

# Redémarrer un service
docker compose -f deployment/docker-compose.yml restart outlookserver

# Voir le statut des services
docker compose -f deployment/docker-compose.yml ps

# Reconstruire les images
docker compose -f deployment/docker-compose.yml build --no-cache

# Tout nettoyer (conteneurs, volumes, images)
docker compose -f deployment/docker-compose.yml down -v --rmi all
```

## 💻 Déploiement en Mode Processus Local

### Prérequis
- Python 3.12+
- pip

### Démarrage

```bash
# Depuis le répertoire racine du projet
cd management
./start_all_services_processes.sh
```

Le script va :
1. Créer les environnements virtuels si nécessaire
2. Installer les dépendances
3. Démarrer les services en arrière-plan
4. Créer les fichiers PID dans `.pids/`
5. Créer les logs dans `.logs/`

### Arrêt

```bash
cd management
./stop_all_services_processes.sh
```

### Logs

Les logs sont disponibles dans le répertoire `.logs/` :
- `.logs/outlookserver.log`
- `.logs/isc.log`

```bash
# Voir les logs en temps réel
tail -f .logs/outlookserver.log
tail -f .logs/isc.log
```

## 🏗️ Architecture Docker

### Dockerfile Multi-Stage

Le `dockerfile` utilise une approche multi-stage pour optimiser les images :

```
base (Python 3.12-slim)
├── outlookserver (Stage pour Outlook)
└── isc (Stage pour Salesforce)
```

**Caractéristiques :**
- Images légères basées sur `python:3.12-slim`
- Utilisateur non-root (`appuser`)
- Health checks intégrés
- Volumes pour la persistance des données

### Docker Compose

Le `docker-compose.yml` orchestre les services :

**Réseau :**
- `ibm-bob-network` : Réseau bridge pour la communication inter-services

**Volumes :**
- `isc-data` : Persistance de la base DuckDB (Salesforce contacts)
- Montages en lecture seule pour les données emails

**Dépendances :**
- ISC attend que Outlook Server soit healthy avant de démarrer

## 🔧 Configuration

### Variables d'Environnement

Les services utilisent les variables suivantes :
- `PYTHONUNBUFFERED=1` : Logs en temps réel

### Ports

| Service | Port | Description |
|---------|------|-------------|
| Outlook Server | 8000 | Microsoft Graph API Mock |
| ISC | 8001 | Salesforce API Mock |

### Volumes et Données

**Mode Docker :**
- Volume `isc-data` : Base DuckDB persistante
- Montage `/app/email_data` : Emails pour seeding (lecture seule)

**Mode Processus :**
- `services/isc/data/contacts.duckdb` : Base DuckDB locale
- `services/outlookserver/data/` : Emails sources

## 🧪 Tests

### Test des Endpoints

```bash
# Health checks
curl http://localhost:8000/health
curl http://localhost:8001/health

# Outlook - Lister les messages
curl "http://localhost:8000/v1.0/me/messages?$top=5" | jq

# Salesforce - Lister les contacts
curl "http://localhost:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact%20LIMIT%205" | jq

# Salesforce - Rechercher par email
curl "http://localhost:8001/services/data/v58.0/query?q=SELECT%20*%20FROM%20Contact%20WHERE%20Email%20LIKE%20'%25@cgi.com'" | jq
```

### Test de Mise à Jour

```bash
# Récupérer un ID de contact
CONTACT_ID=$(curl -s "http://localhost:8001/services/data/v58.0/query?q=SELECT%20Id%20FROM%20Contact%20LIMIT%201" | jq -r '.records[0].Id')

# Mettre à jour le contact
curl -X PATCH "http://localhost:8001/services/data/v58.0/sobjects/Contact/$CONTACT_ID" \
  -H "Content-Type: application/json" \
  -d '{"Title": "VP Engineering", "Phone": "+1-555-999-8888"}'

# Vérifier la mise à jour
curl "http://localhost:8001/services/data/v58.0/sobjects/Contact/$CONTACT_ID" | jq
```

## 📊 Monitoring

### Docker

```bash
# Statistiques des conteneurs
docker stats ibm-bob-outlookserver ibm-bob-isc

# Inspecter un conteneur
docker inspect ibm-bob-outlookserver

# Logs avec timestamps
docker compose -f deployment/docker-compose.yml logs -f --timestamps
```

### Processus

```bash
# Voir les processus
ps aux | grep uvicorn

# Voir les PIDs
cat .pids/outlookserver.pid
cat .pids/isc.pid

# Utilisation mémoire
ps -o pid,rss,vsz,comm -p $(cat .pids/outlookserver.pid)
```

## 🐛 Dépannage

### Docker

**Problème : Les conteneurs ne démarrent pas**
```bash
# Voir les logs détaillés
docker compose -f deployment/docker-compose.yml logs

# Reconstruire sans cache
docker compose -f deployment/docker-compose.yml build --no-cache
docker compose -f deployment/docker-compose.yml up -d
```

**Problème : Port déjà utilisé**
```bash
# Trouver le processus utilisant le port
lsof -i :8000
lsof -i :8001

# Modifier les ports dans docker-compose.yml si nécessaire
```

**Problème : Volume de données corrompu**
```bash
# Supprimer le volume et redémarrer
docker compose -f deployment/docker-compose.yml down -v
docker compose -f deployment/docker-compose.yml up -d
```

### Processus Local

**Problème : Service ne démarre pas**
```bash
# Vérifier les logs
cat .logs/outlookserver.log
cat .logs/isc.log

# Vérifier que le port est libre
lsof -i :8000
lsof -i :8001
```

**Problème : Environnement virtuel corrompu**
```bash
# Supprimer et recréer
rm -rf services/outlookserver/.venv
rm -rf services/isc/.venv
./management/start_all_services_processes.sh
```

## 📚 Documentation Complémentaire

- [Outlook Server README](../services/outlookserver/README.md)
- [ISC README](../services/isc/README.md)
- [ISC Tests](../services/isc/TESTS.md)

## 🔐 Sécurité

**Note :** Ces services sont des mocks pour le développement local uniquement.

- ⚠️ Ne pas exposer sur Internet
- ⚠️ Pas d'authentification implémentée
- ⚠️ Données de test uniquement
- ✅ Utilisateur non-root dans Docker
- ✅ Volumes en lecture seule quand possible

## 🚀 Déploiement en Production

Ces services ne sont **PAS** destinés à la production. Pour un déploiement production :

1. Implémenter l'authentification OAuth2
2. Utiliser HTTPS/TLS
3. Ajouter la validation des entrées
4. Implémenter le rate limiting
5. Utiliser une vraie base de données
6. Ajouter le monitoring et les alertes
7. Configurer les backups

---

**Made with ❤️ for IBM Bob prototyping**