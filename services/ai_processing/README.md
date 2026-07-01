# AI Processing Server - Mock

Serveur mockup pour simuler le traitement IA des contacts de campagne Salesloft.

## 🎯 Fonctionnalités

### Endpoints Disponibles

1. **Check Quality** (`POST /api/check_quality`)
   - Vérifie la qualité des données d'un contact
   - Retourne un score de qualité (0-100)
   - Identifie les problèmes et recommandations

2. **Extract OOO** (`POST /api/extract_ooo`)
   - Extrait les informations d'absence (Out of Office)
   - Détecte le type d'absence (congés, déplacement, etc.)
   - Identifie les contacts alternatifs

3. **Generate Email** (`POST /api/generate_email`)
   - Génère un email personnalisé
   - Adapte le contenu au contexte et au contact
   - Fournit des suggestions d'amélioration

4. **Batch Process** (`POST /api/batch_process`)
   - Traite plusieurs contacts en une seule requête
   - Optimisé pour les opérations en masse

## 🚀 Démarrage

### Installation

```bash
cd services/ai_processing

# Créer l'environnement virtuel
python3 -m venv .venv
source .venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt
```

### Lancement

```bash
python3 src/mock_ai_processing_api.py
```

Le serveur sera accessible sur : **http://localhost:8003**

## 📡 API Documentation

### POST /api/check_quality

Vérifie la qualité des données d'un contact.

**Request:**
```json
{
  "contact_id": "003ABC123",
  "email": "john.doe@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "title": "CTO",
  "phone": "+1-555-123-4567",
  "company": "Example Corp"
}
```

**Response:**
```json
{
  "contact_id": "003ABC123",
  "quality_score": 85,
  "status": "good",
  "issues": [
    "Numéro de téléphone manquant"
  ],
  "recommendations": [
    "Rechercher le numéro sur LinkedIn"
  ],
  "checked_at": "2026-06-30T16:00:00Z",
  "processing_time_ms": 500
}
```

### POST /api/extract_ooo

Extrait les informations d'absence depuis un email.

**Request:**
```json
{
  "contact_id": "003ABC123",
  "email": "john.doe@example.com",
  "email_content": "Je suis en congés..."
}
```

**Response:**
```json
{
  "contact_id": "003ABC123",
  "ooo_detected": true,
  "ooo_type": "vacation",
  "message": "Je suis actuellement en congés jusqu'au 15/07/2026...",
  "return_date": "2026-07-15T00:00:00Z",
  "alternate_contact": {
    "name": "Marie Dupont",
    "email": "m.dupont@example.com",
    "phone": "+33-1-23-45-67-89"
  },
  "confidence": 0.95,
  "extracted_at": "2026-06-30T16:00:00Z",
  "processing_time_ms": 700
}
```

### POST /api/generate_email

Génère un email personnalisé.

**Request:**
```json
{
  "contact_id": "003ABC123",
  "first_name": "John",
  "last_name": "Doe",
  "title": "CTO",
  "company": "Example Corp",
  "cadence_name": "IBM watsonx.data - Lakehouse Architecture",
  "context": "Follow-up after OOO"
}
```

**Response:**
```json
{
  "contact_id": "003ABC123",
  "subject": "Re: IBM watsonx.data - Suivi personnalisé pour Example Corp",
  "body": "Bonjour John,\n\nJ'espère que vous allez bien...",
  "tone": "professional",
  "personalization_score": 0.92,
  "generated_at": "2026-06-30T16:00:00Z",
  "processing_time_ms": 1000,
  "suggestions": [
    "Mentionner un cas client similaire",
    "Proposer une démo technique"
  ]
}
```

### POST /api/batch_process

Traite plusieurs contacts en lot.

**Request:**
```json
{
  "contacts": [
    {"contact_id": "003ABC123", "email": "john@example.com"},
    {"contact_id": "003ABC124", "email": "jane@example.com"}
  ],
  "operation": "check_quality"
}
```

**Response:**
```json
{
  "batch_id": "batch_20260630160000",
  "total_contacts": 2,
  "processed": 2,
  "failed": 0,
  "results": [...],
  "processing_time_ms": 400,
  "completed_at": "2026-06-30T16:00:00Z"
}
```

## 🧪 Tests

### Health Check

```bash
curl http://localhost:8003/health
```

### Test Check Quality

```bash
curl -X POST http://localhost:8003/api/check_quality \
  -H "Content-Type: application/json" \
  -d '{
    "contact_id": "003ABC123",
    "email": "test@example.com",
    "first_name": "Test",
    "last_name": "User"
  }'
```

### Test Extract OOO

```bash
curl -X POST http://localhost:8003/api/extract_ooo \
  -H "Content-Type: application/json" \
  -d '{
    "contact_id": "003ABC123",
    "email": "test@example.com"
  }'
```

### Test Generate Email

```bash
curl -X POST http://localhost:8003/api/generate_email \
  -H "Content-Type: application/json" \
  -d '{
    "contact_id": "003ABC123",
    "first_name": "John",
    "last_name": "Doe",
    "company": "Example Corp",
    "cadence_name": "IBM watsonx.data"
  }'
```

## 🔧 Configuration

### Port

Le serveur écoute sur le port **8003** par défaut. Pour changer :

```python
uvicorn.run(app, host="127.0.0.1", port=8003)
```

### CORS

CORS est activé pour tous les origins en mode développement :

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📊 Données Mockées

### Types d'Absence OOO

- `vacation` : Congés
- `business_trip` : Déplacement professionnel
- `parental_leave` : Congé parental
- `sick_leave` : Arrêt maladie
- `left_company` : A quitté l'entreprise

### Problèmes de Qualité

- Email invalide ou bouncing
- Numéro de téléphone manquant
- Titre professionnel obsolète
- Contact a quitté l'entreprise
- Informations incomplètes
- Doublon détecté
- Entreprise incorrecte

## 🚀 Évolution vers Production

Pour passer en production avec de vrais modèles IA :

1. **Intégrer watsonx.ai**
   ```python
   from ibm_watsonx_ai import APIClient
   ```

2. **Remplacer les fonctions mock**
   - `check_quality()` → Modèle de classification
   - `extract_ooo()` → NLP extraction
   - `generate_email()` → LLM génération

3. **Ajouter la persistance**
   - Sauvegarder les résultats
   - Historique des traitements
   - Métriques de performance

4. **Sécurité**
   - Authentification API
   - Rate limiting
   - Validation des entrées

## 📄 License

IBM Internal Use Only

---

**Made with ❤️ by IBM Bob Team**