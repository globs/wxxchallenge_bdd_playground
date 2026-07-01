#!/bin/bash

# Script de démarrage de tous les services IBM Bob en mode processus local
# Usage: ./start_all_services_processes.sh

set -e

echo "🚀 Démarrage des services IBM Bob en mode processus local..."
echo ""

# Déterminer les chemins
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
OUTLOOK_DIR="$PROJECT_ROOT/services/outlookserver"
ISC_DIR="$PROJECT_ROOT/services/isc"
SALESLOFT_DIR="$PROJECT_ROOT/services/salesloft"

# Créer le répertoire pour les PIDs
PID_DIR="$PROJECT_ROOT/.pids"
mkdir -p "$PID_DIR"

# Créer le répertoire pour les logs
LOG_DIR="$PROJECT_ROOT/.logs"
mkdir -p "$LOG_DIR"

echo "📁 Répertoires:"
echo "   - Projet: $PROJECT_ROOT"
echo "   - PIDs: $PID_DIR"
echo "   - Logs: $LOG_DIR"
echo ""

# Fonction pour démarrer un service
start_service() {
    local SERVICE_NAME=$1
    local SERVICE_DIR=$2
    local PORT=$3
    local PID_FILE="$PID_DIR/${SERVICE_NAME}.pid"
    local LOG_FILE="$LOG_DIR/${SERVICE_NAME}.log"
    
    echo "▶️  Démarrage de $SERVICE_NAME..."
    
    # Vérifier si le service tourne déjà
    if [ -f "$PID_FILE" ]; then
        OLD_PID=$(cat "$PID_FILE")
        if ps -p "$OLD_PID" > /dev/null 2>&1; then
            echo "   ⚠️  $SERVICE_NAME tourne déjà (PID: $OLD_PID)"
            return
        else
            rm "$PID_FILE"
        fi
    fi
    
    # Vérifier que le répertoire existe
    if [ ! -d "$SERVICE_DIR" ]; then
        echo "   ❌ Répertoire non trouvé: $SERVICE_DIR"
        return 1
    fi
    
    # Vérifier que l'environnement virtuel existe
    if [ ! -d "$SERVICE_DIR/.venv" ]; then
        echo "   📦 Création de l'environnement virtuel..."
        cd "$SERVICE_DIR"
        python3 -m venv .venv
        .venv/bin/pip install -q -r requirements.txt
    fi
    
    # Démarrer le service
    cd "$SERVICE_DIR"
    
    # Déterminer le nom du module en fonction du service
    case "$(basename "$SERVICE_DIR")" in
        "outlookserver")
            MODULE="src.mock_graph_api:app"
            ;;
        "isc")
            MODULE="src.mock_salesforce_api:app"
            ;;
        "salesloft")
            MODULE="src.mock_salesloft_api:app"
            ;;
        *)
            echo "   ❌ Service inconnu: $(basename "$SERVICE_DIR")"
            return 1
            ;;
    esac
    
    .venv/bin/uvicorn "$MODULE" \
        --host 127.0.0.1 \
        --port "$PORT" \
        > "$LOG_FILE" 2>&1 &
    
    local PID=$!
    echo $PID > "$PID_FILE"
    
    echo "   ✅ $SERVICE_NAME démarré (PID: $PID, Port: $PORT)"
    echo "   📝 Logs: $LOG_FILE"
}

# Démarrer Outlook Server
echo "1️⃣  Outlook Server (Microsoft Graph API)"
start_service "outlookserver" "$OUTLOOK_DIR" 8000
echo ""

# Attendre un peu avant de démarrer le second service
sleep 2

# Démarrer ISC (Salesforce)
echo "2️⃣  ISC (Salesforce API)"
start_service "isc" "$ISC_DIR" 8001
echo ""

# Attendre un peu avant de démarrer le troisième service
sleep 2

# Démarrer Salesloft
echo "3️⃣  Salesloft (Salesloft API)"
start_service "salesloft" "$SALESLOFT_DIR" 8002
echo ""

# Attendre que les services soient prêts
echo "⏳ Attente du démarrage des services..."
sleep 5
echo ""

# Tester les endpoints
echo "🧪 Test des endpoints..."
echo ""

# Test Outlook Server
echo "  📧 Outlook Server:"
if curl -s -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "    ✅ http://localhost:8000/health - OK"
else
    echo "    ❌ http://localhost:8000/health - FAILED"
    echo "    📝 Voir les logs: $LOG_DIR/outlookserver.log"
fi
echo ""

# Test ISC
echo "  💼 ISC (Salesforce):"
if curl -s -f http://localhost:8001/health > /dev/null 2>&1; then
    echo "    ✅ http://localhost:8001/health - OK"
    ISC_CONTACTS=$(curl -s http://localhost:8001/health | python3 -c "import sys, json; print(json.load(sys.stdin)['contacts_count'])" 2>/dev/null || echo "unknown")
    echo "    Contacts: $ISC_CONTACTS"
else
    echo "    ❌ http://localhost:8001/health - FAILED"
    echo "    📝 Voir les logs: $LOG_DIR/isc.log"
fi
echo ""

# Test Salesloft
echo "  🎯 Salesloft:"
if curl -s -f http://localhost:8002/health > /dev/null 2>&1; then
    echo "    ✅ http://localhost:8002/health - OK"
    CADENCES_COUNT=$(curl -s http://localhost:8002/v2/cadences.json | python3 -c "import sys, json; print(json.load(sys.stdin)['metadata']['count'])" 2>/dev/null || echo "unknown")
    echo "    Cadences: $CADENCES_COUNT"
else
    echo "    ❌ http://localhost:8002/health - FAILED"
    echo "    📝 Voir les logs: $LOG_DIR/salesloft.log"
fi
echo ""

# Afficher les processus
echo "📊 Processus en cours:"
ps aux | grep -E "uvicorn.*mock_(graph|salesforce|salesloft)_api" | grep -v grep || echo "   Aucun processus trouvé"
echo ""

echo "✅ Services démarrés avec succès!"
echo ""
echo "🌐 URLs des services:"
echo "   - Outlook Server: http://localhost:8000"
echo "   - ISC (Salesforce): http://localhost:8001"
echo "   - Salesloft: http://localhost:8002"
echo ""
echo "📝 Logs:"
echo "   - Outlook: $LOG_DIR/outlookserver.log"
echo "   - ISC: $LOG_DIR/isc.log"
echo "   - Salesloft: $LOG_DIR/salesloft.log"
echo ""
echo "🛑 Pour arrêter les services:"
echo "   ./stop_all_services_processes.sh"
echo ""

# Made with Bob
