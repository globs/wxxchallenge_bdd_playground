#!/bin/bash

# Script de lancement du Mock Salesforce API
# Usage: ./run.sh

set -e

echo "🚀 Démarrage du Mock Salesforce API..."

# Vérifier que nous sommes dans le bon répertoire
if [ ! -f "src/mock_salesforce_api.py" ]; then
    echo "❌ Erreur: Veuillez exécuter ce script depuis le répertoire services/isc/"
    exit 1
fi

# Vérifier si l'environnement virtuel existe
if [ ! -d ".venv" ]; then
    echo "📦 Création de l'environnement virtuel..."
    python3 -m venv .venv
fi

# Activer l'environnement virtuel
echo "🔧 Activation de l'environnement virtuel..."
source .venv/bin/activate

# Installer/mettre à jour les dépendances
echo "📥 Installation des dépendances..."
pip install -q -r requirements.txt

# Lancer l'API
echo "✅ Lancement de l'API sur http://127.0.0.1:8001"
echo ""
uvicorn src.mock_salesforce_api:app --reload --port 8001

# Made with Bob
