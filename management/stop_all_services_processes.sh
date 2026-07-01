#!/bin/bash

# Script d'arrêt de tous les services IBM Bob en mode processus local
# Usage: ./stop_all_services_processes.sh

set -e

echo "🛑 Arrêt des services IBM Bob en mode processus local..."
echo ""

# Déterminer les chemins
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
PID_DIR="$PROJECT_ROOT/.pids"

echo "📁 Répertoire des PIDs: $PID_DIR"
echo ""

# Fonction pour arrêter un service
stop_service() {
    local SERVICE_NAME=$1
    local PID_FILE="$PID_DIR/${SERVICE_NAME}.pid"
    
    if [ ! -f "$PID_FILE" ]; then
        echo "  ⚠️  $SERVICE_NAME: Pas de fichier PID trouvé"
        return
    fi
    
    local PID=$(cat "$PID_FILE")
    
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "  ⏹️  Arrêt de $SERVICE_NAME (PID: $PID)..."
        kill "$PID" 2>/dev/null || true
        
        # Attendre que le processus se termine
        local TIMEOUT=10
        local COUNT=0
        while ps -p "$PID" > /dev/null 2>&1 && [ $COUNT -lt $TIMEOUT ]; do
            sleep 1
            COUNT=$((COUNT + 1))
        done
        
        # Forcer l'arrêt si nécessaire
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "  ⚠️  Forçage de l'arrêt de $SERVICE_NAME..."
            kill -9 "$PID" 2>/dev/null || true
        fi
        
        echo "  ✅ $SERVICE_NAME arrêté"
    else
        echo "  ℹ️  $SERVICE_NAME n'est pas en cours d'exécution"
    fi
    
    rm -f "$PID_FILE"
}

# Arrêter les services
echo "📊 Services à arrêter:"
echo ""

stop_service "outlookserver"
stop_service "isc"
stop_service "salesloft"

echo ""

# Vérifier qu'il n'y a plus de processus
echo "🔍 Vérification des processus restants..."
REMAINING=$(ps aux | grep -E "uvicorn.*mock_(graph|salesforce|salesloft)_api" | grep -v grep | wc -l)

if [ "$REMAINING" -eq 0 ]; then
    echo "  ✅ Aucun processus restant"
else
    echo "  ⚠️  Processus restants détectés:"
    ps aux | grep -E "uvicorn.*mock_(graph|salesforce|salesloft)_api" | grep -v grep
    echo ""
    echo "  💡 Pour les arrêter manuellement:"
    echo "     pkill -f 'uvicorn.*mock_(graph|salesforce|salesloft)_api'"
fi

echo ""
echo "✅ Arrêt terminé"
echo ""

# Nettoyer les répertoires temporaires (optionnel)
echo "💡 Options de nettoyage:"
echo ""
echo "  Pour supprimer les logs:"
echo "    rm -rf $PROJECT_ROOT/.logs"
echo ""
echo "  Pour supprimer les PIDs:"
echo "    rm -rf $PROJECT_ROOT/.pids"
echo ""
echo "  Pour supprimer les bases de données:"
echo "    rm -f $PROJECT_ROOT/services/isc/data/contacts.duckdb"
echo ""

# Made with Bob
