# 🚀 Guide de Démarrage Rapide - IBM Bob Campaign Contact Groom

## Vue d'ensemble

Cette application permet de maximiser la performance des campagnes Salesloft en vérifiant la qualité des données contacts, en extrayant les informations d'absence (OOO), et en générant des emails personnalisés.

## ⚡ Démarrage en 3 Minutes

### 1. Prérequis

- Python 3.12+
- Terminal bash/zsh

### 2. Lancer l'Application

```bash
# Cloner le projet (si pas déjà fait)
cd /Users/vincentgautier/Documents/code/ibm_repo/wxchallengebdd

# Lancer tous les services
cd management
./start_all_with_frontend.sh
```

### 3. Ouvrir l'Application

Ouvrir dans votre navigateur : **http://localhost:8080**

## 📱 Utilisation de l'Interface

### Étape 1 : Sélectionner une Cadence Salesloft

1. L'application affiche toutes les cadences disponibles
2. Cliquez sur une cadence (ex: "IBM watsonx.data - Lakehouse Architecture")
3. Vous passez automatiquement à l'étape suivante

### Étape 2 : Sélectionner votre Territoire

1. Recherchez une entreprise dans la barre de recherche
2. Cliquez sur un territoire (ex: "Capgemini", "Orange", "BNP Paribas")
3. Vous passez automatiquement à l'étape suivante

### Étape 3 : Groom des Contacts

Pour chaque contact, vous pouvez :

#### ✓ Check Quality (Vérifier la Qualité)
- Analyse la qualité des données du contact
- Score de 0 à 100
- Identifie les problèmes (email invalide, téléphone manquant, etc.)
- Fournit des recommandations

#### 📧 Extract OOO (Extraire les Infos d'Absence)
- Détecte si le contact est absent
- Type d'absence (congés, déplacement, etc.)
- Date de retour
- Contact alternatif si disponible

#### ✉️ Generate Email (Générer un Email)
- Crée un email personnalisé
- Adapté au contexte et au contact
- Score de personnalisation
- Suggestions d'amélioration
- Bouton pour copier ou envoyer

#### ⚡ Traiter Tout (Batch Processing)
- Sélectionnez plusieurs contacts (checkbox)
- Cliquez sur "Traiter tout"
- Traitement en masse de tous les contacts sélectionnés

## 🎯 Exemple de Workflow Complet

```
1. Sélectionner "IBM watsonx.data - Lakehouse Architecture"
   ↓
2. Sélectionner "Capgemini" (69 contacts)
   ↓
3. Pour chaque contact :
   - Vérifier la qualité → Score 85/100
   - Extraire OOO → En congés jusqu'au 15/07
   - Générer email → Email personnalisé créé
   ↓
4. Traiter plusieurs contacts en lot
```

## 🔧 Services Backend

L'application utilise 5 services :

| Service | Port | Description |
|---------|------|-------------|
| Frontend | 8080 | Interface web |
| Outlook | 8000 | Emails OOO |
| Salesforce | 8001 | Contacts |
| Salesloft | 8002 | Cadences |
| AI Processing | 8003 | Traitement IA |

## 📊 Données Disponibles

### Cadences (10)
- IBM Confluent Kafka
- IBM DataStax AstraDB
- IBM watsonx.data
- IBM Db2
- IBM Instana
- IBM Cloud Pak for Data
- IBM Netezza
- IBM DataStage
- IBM Cognos Analytics
- IBM Apptio

### Territoires (81 entreprises)
Incluant : Capgemini, Orange, CGI, Inetum, Accenture, Sopra Steria, Alten, etc.

### Contacts (174+)
Extraits automatiquement des emails OOO

## 🛑 Arrêter l'Application

```bash
cd management
./stop_all_with_frontend.sh
```

## 🐛 Dépannage

### L'application ne démarre pas

```bash
# Vérifier que les ports ne sont pas utilisés
lsof -i :8080
lsof -i :8003

# Tuer les processus si nécessaire
kill -9 <PID>

# Relancer
./start_all_with_frontend.sh
```

### Pas de cadences affichées

- Vérifier que le service Salesloft est démarré
- Ouvrir la console du navigateur (F12) pour voir les erreurs
- Vérifier : `curl http://localhost:8002/health`

### Pas de contacts affichés

- Vérifier que le service Salesforce est démarré
- Vérifier : `curl http://localhost:8001/health`
- La base de données se crée automatiquement au premier démarrage

### Les actions AI ne fonctionnent pas

- Vérifier que le service AI Processing est démarré
- Vérifier : `curl http://localhost:8003/health`

## 📝 Logs

Les logs sont dans `.logs/` :

```bash
# Voir les logs en temps réel
tail -f .logs/frontend.log
tail -f .logs/ai_processing.log
tail -f .logs/salesloft.log
tail -f .logs/isc.log
tail -f .logs/outlookserver.log
```

## 🎨 Fonctionnalités Avancées

### Recherche de Territoire
Tapez dans la barre de recherche pour filtrer les entreprises par nom ou domaine.

### Sélection Multiple
Cochez plusieurs contacts et utilisez "Traiter tout" pour un traitement en masse.

### Navigation
Utilisez le bouton "← Retour" pour revenir à l'étape précédente.

### Notifications
Des notifications toast apparaissent pour confirmer les actions.

## 📚 Documentation Complète

- [README Principal](README.md)
- [Frontend](services/frontend/README.md)
- [AI Processing](services/ai_processing/README.md)
- [Salesloft API](services/salesloft/README.md)
- [Salesforce API](services/isc/README.md)
- [Outlook API](services/outlookserver/README.md)

## 🎓 Vidéo de Démonstration

*(À venir)*

## 💡 Conseils

1. **Commencez simple** : Testez avec une cadence et un territoire
2. **Explorez les actions** : Essayez chaque action sur un contact
3. **Utilisez le batch** : Pour traiter plusieurs contacts rapidement
4. **Consultez les logs** : En cas de problème, les logs sont très utiles

## 🚀 Prochaines Étapes

1. Tester l'application complète
2. Personnaliser les cadences
3. Ajouter vos propres territoires
4. Intégrer avec de vrais services (watsonx.ai, etc.)

---

**Besoin d'aide ?** Consultez la [documentation complète](README.md) ou créez une issue.

**Made with ❤️ by IBM Bob Team**