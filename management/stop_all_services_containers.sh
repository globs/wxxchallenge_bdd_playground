#!/bin/bash

# Script d'arrêt de tous les services IBM Bob en mode Docker
# Usage: ./stop_all_services_containers.sh

set -e

echo "🛑 Arrêt des services IBM Bob en mode Docker..."
echo ""

# Vérifier que Docker est installé
if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé."
    exit 1
fi

# Se déplacer dans le répertoire deployment
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
DEPLOYMENT_DIR="$PROJECT_ROOT/deployment"

cd "$DEPLOYMENT_DIR"

echo "📁 Répertoire de déploiement: $DEPLOYMENT_DIR"
echo ""

# Afficher les conteneurs en cours d'exécution
echo "📊 Conteneurs en cours d'exécution:"
docker compose ps
echo ""

# Arrêter les services
echo "⏹️  Arrêt des services..."
docker compose down
echo ""

# Vérifier qu'il n'y a plus de conteneurs
RUNNING=$(docker compose ps -q | wc -l)
if [ "$RUNNING" -eq 0 ]; then
    echo "✅ Tous les services sont arrêtés"
else
    echo "⚠️  Certains conteneurs sont encore en cours d'exécution"
    docker compose ps
fi
echo ""

# Options supplémentaires
echo "💡 Options supplémentaires:"
echo ""
echo "  Pour supprimer également les volumes (⚠️  supprime la base DuckDB):"
echo "    docker compose -f $DEPLOYMENT_DIR/docker-compose.yml down -v"
echo ""
echo "  Pour supprimer les images Docker:"
echo "    docker compose -f $DEPLOYMENT_DIR/docker-compose.yml down --rmi all"
echo ""
echo "  Pour tout nettoyer (conteneurs, volumes, images):"
echo "    docker compose -f $DEPLOYMENT_DIR/docker-compose.yml down -v --rmi all"
echo ""

# Made with Bob
