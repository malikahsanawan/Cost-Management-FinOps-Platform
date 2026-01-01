#!/bin/bash

# Setup script for FinOps Platform

set -e

echo "=========================================="
echo "FinOps Platform - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p data/cost_data
mkdir -p data/recommendations
mkdir -p data/alerts
mkdir -p logs

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cat > .env << EOF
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
    echo ".env file created. Please edit it with your configuration."
fi

echo ""
echo "=========================================="
echo "Setup complete!"
echo "=========================================="
echo ""
echo "To run the platform:"
echo "  source venv/bin/activate"
echo "  python src/main.py"
echo ""
echo "Or use the run script:"
echo "  ./run.sh"
echo ""

