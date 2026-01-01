#!/bin/bash

# FinOps Platform Runner Script
# This script helps run the FinOps platform with proper setup

set -e

echo "=========================================="
echo "FinOps Platform - Cost Management System"
echo "=========================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if [ ! -f "venv/bin/python" ] || ! python -c "import boto3" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << 'EOF'
# AWS Configuration
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_REGION=us-east-1

# Kubecost Configuration
KUBECOST_API_URL=http://localhost:9090
KUBECOST_API_KEY=

# Infracost Configuration
INFRACOST_API_KEY=
INFRACOST_CLOUD_PRICING_API_ENDPOINT=https://pricing.api.infracost.io

# Alert Configuration
ALERT_EMAIL_ENABLED=false
ALERT_EMAIL_SMTP_HOST=smtp.gmail.com
ALERT_EMAIL_SMTP_PORT=587
ALERT_EMAIL_USERNAME=
ALERT_EMAIL_PASSWORD=
ALERT_EMAIL_RECIPIENTS=

# Cost Thresholds
COST_THRESHOLD_WARNING=1000
COST_THRESHOLD_CRITICAL=5000
COST_INCREASE_THRESHOLD_PERCENT=20

# Application Configuration
LOG_LEVEL=INFO
DATA_RETENTION_DAYS=90
EOF
    echo ".env file created. Please edit it with your configuration if needed."
fi

# Create necessary directories
mkdir -p data/cost_data
mkdir -p data/recommendations
mkdir -p data/alerts
mkdir -p logs

# Run the platform
echo ""
echo "Starting FinOps Platform..."
echo ""

python src/main.py "$@"

