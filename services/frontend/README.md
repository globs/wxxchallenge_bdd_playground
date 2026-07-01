# Frontend - Salesloft Campaign Contact Groom

Interface web pour l'application IBM Bob de groom des contacts de campagne Salesloft.

## 🎯 Fonctionnalités

### Workflow en 3 étapes

1. **Sélection de Cadence Salesloft**
   - Affichage de toutes les cadences disponibles
   - Filtrage par priorité et statut
   - Visualisation du nombre de contacts par cadence

2. **Sélection de Territoire**
   - Liste des entreprises clientes IBM
   - Recherche par nom d'entreprise ou domaine
   - Affichage du nombre de contacts par territoire

3. **Groom des Contacts**
   - Table interactive avec tous les contacts du territoire
   - Actions disponibles pour chaque contact :
     - ✓ **Check Quality** : Vérification de la qualité des données
     - 📧 **Extract OOO** : Extraction des informations d'absence
     - ✉️ **Generate Email** : Génération d'email personnalisé
   - Traitement par lot de plusieurs contacts

## 🏗️ Architecture

```
services/frontend/
├── src/
│   └── frontend_server.py      # Serveur FastAPI pour servir le frontend
├── public/
│   ├── index.html               # Page principale
│   ├── styles.css               # Styles CSS
│   └── app.js                   # Logique JavaScript
├── data/
│   └── companies.json           # Données des territoires (généré)
├── extract_companies.py         # Script d'extraction des entreprises
└── requirements.txt             # Dépendances Python
```

## 🚀 Démarrage

### Prérequis

- Python 3.12+
- Les services backend doivent être démarrés :
  - Salesloft API (port 8002)
  - Salesforce API (port 8001)
  - AI Processing API (port 8003)

### Installation

```bash
cd services/frontend

# Créer l'environnement virtuel
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Générer les données des territoires
python3 extract_companies.py
```

### Lancement

```bash
# Démarrer le serveur frontend
python3 src/frontend_server.py
```

Le frontend sera accessible sur : **http://localhost:8080**

## 📡 APIs Utilisées

Le frontend communique avec les services suivants :

| Service | Port | Endpoint | Usage |
|---------|------|----------|-------|
| Salesloft | 8002 | `/v2/cadences.json` | Liste des cadences |
| Salesforce | 8001 | `/services/data/v58.0/query` | Contacts par territoire |
| AI Processing | 8003 | `/api/check_quality` | Vérification qualité |
| AI Processing | 8003 | `/api/extract_ooo` | Extraction OOO |
| AI Processing | 8003 | `/api/generate_email` | Génération email |
| AI Processing | 8003 | `/api/batch_process` | Traitement par lot |

## 🎨 Interface Utilisateur

### Design

- **Framework CSS** : Vanilla CSS avec design moderne
- **Couleurs** : Palette IBM (violet/bleu)
- **Responsive** : Compatible mobile et desktop
- **Animations** : Transitions fluides et feedback visuel

### Composants

- **Cards** : Pour les cadences et territoires
- **Table** : Pour la liste des contacts
- **Modal** : Pour afficher les résultats AI
- **Toast** : Pour les notifications
- **Loading** : Spinners pendant les chargements

## 🔧 Configuration

### Ports des Services

Modifiez les ports dans `public/app.js` si nécessaire :

```javascript
const API_CONFIG = {
    salesloft: 'http://localhost:8002',
    salesforce: 'http://localhost:8001',
    outlook: 'http://localhost:8000',
    aiProcessing: 'http://localhost:8003'
};
```

## 📊 Données

### Génération des Territoires

Le script `extract_companies.py` :
1. Parse les emails OOO du répertoire `../outlookserver/data/`
2. Extrait les domaines d'entreprise
3. Mappe les domaines vers les noms d'entreprise
4. Génère `data/companies.json`

### Format des Données

```json
{
  "id": 1,
  "name": "Capgemini",
  "domain": "capgemini.com",
  "contact_count": 69,
  "contacts": [...]
}
```

## 🧪 Tests

### Test Manuel

1. Démarrer tous les services backend
2. Démarrer le frontend
3. Ouvrir http://localhost:8080
4. Suivre le workflow :
   - Sélectionner une cadence
   - Sélectionner un territoire
   - Tester les actions sur les contacts

### Vérification des APIs

```bash
# Health check frontend
curl http://localhost:8080/health

# Vérifier les données des territoires
curl http://localhost:8080/data/companies.json
```

## 🐛 Dépannage

### Le frontend ne charge pas les cadences

- Vérifier que le service Salesloft est démarré sur le port 8002
- Vérifier la console du navigateur pour les erreurs CORS

### Pas de contacts affichés

- Vérifier que le service Salesforce est démarré sur le port 8001
- Vérifier que la base de données DuckDB contient des contacts

### Les actions AI ne fonctionnent pas

- Vérifier que le service AI Processing est démarré sur le port 8003
- Vérifier les logs du serveur AI Processing

### Erreur CORS

Les services backend doivent avoir CORS activé. Vérifier que chaque service FastAPI a :

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📝 Développement

### Structure du Code JavaScript

- **State Management** : Objet global `state`
- **API Calls** : Fonctions async/await
- **UI Updates** : Manipulation DOM vanilla
- **Navigation** : Système de steps

### Ajout de Nouvelles Fonctionnalités

1. Ajouter l'endpoint dans le service backend approprié
2. Créer la fonction d'appel API dans `app.js`
3. Ajouter le bouton/action dans l'interface
4. Implémenter l'affichage du résultat

## 🚀 Déploiement

### Production

Pour un déploiement en production :

1. Utiliser un serveur web comme Nginx
2. Servir les fichiers statiques directement
3. Configurer HTTPS
4. Mettre à jour les URLs des APIs
5. Minifier CSS et JavaScript

### Docker

Le frontend peut être ajouté au `docker-compose.yml` :

```yaml
frontend:
  build:
    context: ./services/frontend
  ports:
    - "8080:8080"
  depends_on:
    - salesloft
    - isc
    - ai_processing
```

## 📄 License

IBM Internal Use Only

---

**Made with ❤️ by IBM Bob Team**