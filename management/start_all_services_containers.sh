#!/bin/bash

# Script de démarrage de tous les services IBM Bob en mode Docker
# Usage: ./start_all_services_containers.sh

set -e

echo "🚀 Démarrage des services IBM Bob en mode Docker..."
echo ""

# Vérifier que Docker est installé
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé. Veuillez installer Docker Desktop."
    exit 1
fi

# Vérifier que Docker Compose est disponible
if ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose n'est pas disponible. Veuillez installer Docker Compose."
    exit 1
fi

# Se déplacer dans le répertoire deployment
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
DEPLOYMENT_DIR="$PROJECT_ROOT/deployment"

cd "$DEPLOYMENT_DIR"

echo "📁 Répertoire de déploiement: $DEPLOYMENT_DIR"
echo ""

# Arrêter les conteneurs existants s'ils tournent
echo "🛑 Arrêt des conteneurs existants..."
docker compose down 2>/dev/null || true
echo ""

# Construire les images
echo "🔨 Construction des images Docker..."
docker compose build --no-cache
echo ""

# Démarrer les services
echo "▶️  Démarrage des services..."
docker compose up -d
echo ""

# Attendre que les services soient prêts
echo "⏳ Attente du démarrage des services..."
sleep 5

# Vérifier le statut des services
echo ""
echo "📊 Statut des services:"
docker compose ps
echo ""

# Tester les endpoints
echo "🧪 Test des endpoints..."
echo ""

# Test Outlook Server
echo "  📧 Outlook Server (Microsoft Graph API):"
if curl -s -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "    ✅ http://localhost:8000/health - OK"
    OUTLOOK_STATUS=$(curl -s http://localhost:8000/health | python3 -c "import sys, json; print(json.load(sys.stdin)['status'])" 2>/dev/null || echo "unknown")
    echo "    Status: $OUTLOOK_STATUS"
else
    echo "    ❌ http://localhost:8000/health - FAILED"
fi
echo ""

# Test ISC (Salesforce)
echo "  💼 ISC (Salesforce API):"
if curl -s -f http://localhost:8001/health > /dev/null 2>&1; then
    echo "    ✅ http://localhost:8001/health - OK"
    ISC_CONTACTS=$(curl -s http://localhost:8001/health | python3 -c "import sys, json; print(json.load(sys.stdin)['contacts_count'])" 2>/dev/null || echo "unknown")
    echo "    Contacts: $ISC_CONTACTS"
else
    echo "    ❌ http://localhost:8001/health - FAILED"
fi
echo ""

# Test Salesloft
echo "  🎯 Salesloft (Salesloft API):"
if curl -s -f http://localhost:8002/health > /dev/null 2>&1; then
    echo "    ✅ http://localhost:8002/health - OK"
    CADENCES_COUNT=$(curl -s http://localhost:8002/v2/cadences.json | python3 -c "import sys, json; print(json.load(sys.stdin)['metadata']['count'])" 2>/dev/null || echo "unknown")
    echo "    Cadences: $CADENCES_COUNT"
else
    echo "    ❌ http://localhost:8002/health - FAILED"
fi
echo ""

# Afficher les logs en temps réel (optionnel)
echo "📝 Pour voir les logs en temps réel:"
echo "   docker compose -f $DEPLOYMENT_DIR/docker-compose.yml logs -f"
echo ""

echo "✅ Services démarrés avec succès!"
echo ""
echo "🌐 URLs des services:"
echo "   - Outlook Server: http://localhost:8000"
echo "   - ISC (Salesforce): http://localhost:8001"
echo "   - Salesloft: http://localhost:8002"
echo ""
echo "📚 Documentation:"
echo "   - Outlook: $PROJECT_ROOT/services/outlookserver/README.md"
echo "   - ISC: $PROJECT_ROOT/services/isc/README.md"
echo "   - Salesloft: $PROJECT_ROOT/services/salesloft/README.md"
echo ""
echo "🛑 Pour arrêter les services:"
echo "   ./stop_all_services_containers.sh"
echo ""

# Made with Bob
