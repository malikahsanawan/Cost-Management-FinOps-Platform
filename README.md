# Cost Management & FinOps Platform

A comprehensive Cost Management and FinOps (Financial Operations) platform that integrates with AWS Cost Explorer, Kubecost, and Infracost to provide cost visibility, optimization recommendations, and alerting capabilities.

## Architecture

```
Cloud APIs → Cost Data → Kubecost → Recommendations → Alerts
```

The platform follows this data flow:
1. **Cloud APIs**: Collects cost data from AWS Cost Explorer, Kubecost, and Infracost
2. **Cost Data**: Processes and stores cost data from all sources
3. **Kubecost**: Analyzes Kubernetes cluster costs and efficiency
4. **Recommendations**: Generates cost optimization recommendations
5. **Alerts**: Monitors costs and sends alerts for anomalies, spikes, and budget overruns

## Features

- ✅ **Multi-Source Cost Collection**: AWS Cost Explorer, Kubecost, and Infracost integration
- ✅ **Cost Data Processing**: Aggregates and stores cost data from multiple sources
- ✅ **Recommendation Engine**: Generates actionable cost optimization recommendations
- ✅ **Alerting System**: Monitors costs and alerts on anomalies, spikes, and budget issues
- ✅ **Data Retention**: Configurable data retention and cleanup
- ✅ **Extensible Architecture**: Easy to add new cost sources and rules

## Tech Stack

- **Python 3.8+**: Core application language
- **Kubecost**: Kubernetes cost monitoring and optimization
- **AWS Cost Explorer**: AWS cost analysis via boto3
- **Infracost**: Infrastructure cost estimation
- **Docker Compose**: Container orchestration for Kubecost
- **YAML/JSON**: Configuration and data storage

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Docker and Docker Compose (for Kubecost)
- AWS Account with Cost Explorer API access (optional)
- Kubernetes cluster (optional, for Kubecost)
- Terraform (optional, for Infracost)

## Quick Start

### Option 1: Using Setup Script (Recommended)

```bash
cd /home/champ/site/folder-26
chmod +x setup.sh
./setup.sh
```

This will:
- Create a virtual environment
- Install all dependencies
- Create necessary directories
- Create a `.env` file

### Option 2: Manual Installation

#### 1. Navigate to the Project

```bash
cd /home/champ/site/folder-26
```

#### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Or if you encounter permission issues:

```bash
pip install --user -r requirements.txt
```

#### 4. Configure Environment

The `.env` file should already exist. If not, create it:

```bash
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
```

Edit `.env` file with your configuration:

```bash
# AWS Configuration (optional)
AWS_ACCESS_KEY_ID=your_aws_access_key_id
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
AWS_REGION=us-east-1

# Kubecost Configuration
KUBECOST_API_URL=http://localhost:9090
KUBECOST_API_KEY=your_kubecost_api_key  # Optional

# Infracost Configuration (optional)
INFRACOST_API_KEY=your_infracost_api_key

# Alert Configuration (optional)
ALERT_EMAIL_ENABLED=false
ALERT_EMAIL_SMTP_HOST=smtp.gmail.com
ALERT_EMAIL_SMTP_PORT=587
ALERT_EMAIL_USERNAME=your_email@gmail.com
ALERT_EMAIL_PASSWORD=your_app_password
ALERT_EMAIL_RECIPIENTS=alerts@example.com

# Cost Thresholds
COST_THRESHOLD_WARNING=1000
COST_THRESHOLD_CRITICAL=5000
COST_INCREASE_THRESHOLD_PERCENT=20
```

### 5. Configure Application Settings

Edit `config.yaml` to customize:
- Cost collection intervals
- Recommendation rules
- Alert thresholds
- Data retention policies

### 6. Start Kubecost (Optional)

If you want to use Kubecost, start it with Docker Compose:

```bash
docker-compose up -d
```

This will start:
- Kubecost on port 9090
- Prometheus on port 9091

Wait for services to be healthy (check with `docker-compose ps`).

## Testing the Installation

Before running the full platform, test that everything is set up correctly:

```bash
python3 test_platform.py
```

This will test:
- All module imports
- Platform initialization
- Data processing
- Recommendation engine
- Alert system

## Usage

### Basic Usage

Run a full analysis (collects data and generates recommendations):

```bash
python3 src/main.py
```

Or use the run script:

```bash
./run.sh
```

### Advanced Usage

#### Collect Data Only

```bash
python src/main.py --collect-only --days 30
```

#### Analyze Existing Data Only

```bash
python src/main.py --analyze-only --days 30
```

#### Custom Time Period

```bash
python src/main.py --days 7  # Analyze last 7 days
```

#### Cleanup Old Data

```bash
python src/main.py --cleanup
```

### Command Line Options

```
--days N          Number of days to analyze (default: 30)
--collect-only    Only collect data, do not analyze
--analyze-only    Only analyze existing data, do not collect
--cleanup         Clean up old data files
```

## Project Structure

```
folder-26/
├── src/
│   ├── __init__.py
│   ├── main.py                 # Main application entry point
│   ├── config.py               # Configuration management
│   ├── aws_cost_explorer.py    # AWS Cost Explorer integration
│   ├── kubecost.py             # Kubecost integration
│   ├── infracost.py            # Infracost integration
│   ├── data_processor.py       # Cost data processing pipeline
│   ├── recommendations.py      # Recommendation engine
│   └── alerts.py               # Alerting system
├── data/                       # Data storage (created automatically)
│   ├── cost_data/              # Cost data files
│   ├── recommendations/        # Recommendation files
│   └── alerts/                 # Alert files
├── logs/                       # Log files (created automatically)
├── prometheus-config/          # Prometheus configuration
├── docker-compose.yml          # Docker Compose configuration
├── config.yaml                 # Application configuration
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables example
├── .gitignore                  # Git ignore file
└── README.md                   # This file
```

## Configuration

### Environment Variables (.env)

- **AWS Configuration**: Required for AWS Cost Explorer integration
- **Kubecost Configuration**: Required for Kubecost integration
- **Infracost Configuration**: Required for Infracost integration
- **Alert Configuration**: Optional, for email alerts
- **Cost Thresholds**: Configurable warning and critical thresholds

### Application Configuration (config.yaml)

- **AWS Cost Explorer**: Enable/disable, granularity, metrics
- **Kubecost**: Enable/disable, API endpoints, timeouts
- **Infracost**: Enable/disable, currency, output format
- **Recommendations**: Rules and thresholds for recommendations
- **Alerts**: Alert channels and rules
- **Data Processing**: Batch size, retention, storage path
- **Logging**: Log level and format

## Understanding the Output

### Cost Data

The platform collects and aggregates cost data from:
- **AWS**: Service-level costs from AWS Cost Explorer
- **Kubecost**: Namespace and pod-level costs from Kubernetes
- **Infracost**: Infrastructure cost estimates from Terraform

### Recommendations

Recommendations are categorized by:
- **Type**: idle_resources, oversized_instances, unused_resources, cost_optimization, rightsizing
- **Severity**: high, medium, low
- **Estimated Savings**: Potential cost savings if recommendation is implemented

### Alerts

Alerts are generated for:
- **Cost Spikes**: Significant cost increases
- **Budget Exceeded**: Costs exceeding configured thresholds
- **Anomalies**: Unusual cost patterns

## Troubleshooting

### AWS Cost Explorer Not Working

1. Verify AWS credentials in `.env`
2. Ensure IAM permissions include `ce:GetCostAndUsage`
3. Check AWS region configuration

### Kubecost Not Available

1. Ensure Docker Compose services are running: `docker-compose ps`
2. Check Kubecost health: `curl http://localhost:9090/health`
3. Verify `KUBECOST_API_URL` in `.env`
4. The platform will use mock data if Kubecost is unavailable

### Infracost Not Working

1. Install Infracost CLI: `brew install infracost` (macOS) or see [Infracost docs](https://www.infracost.io/docs/)
2. Verify API key in `.env`
3. Ensure Terraform directory is accessible

### No Data Collected

1. Check logs in `logs/finops.log`
2. Verify all services are enabled in `config.yaml`
3. Ensure at least one data source is configured

### Permission Errors

1. Ensure write permissions for `data/` and `logs/` directories
2. Check file system permissions

## Development

### Running Tests

```bash
# Run the platform in test mode
python src/main.py --days 7
```

### Adding New Cost Sources

1. Create a new module in `src/` (e.g., `src/azure_cost.py`)
2. Implement data collection methods
3. Integrate with `src/main.py`
4. Update `src/data_processor.py` to handle new source

### Adding New Recommendation Rules

1. Edit `config.yaml` to add new rule
2. Implement rule logic in `src/recommendations.py`
3. Add rule check in `generate_recommendations()` method

### Adding New Alert Rules

1. Edit `config.yaml` to add new alert rule
2. Implement alert logic in `src/alerts.py`
3. Add alert check in `check_and_alert()` method

## Best Practices

1. **Regular Monitoring**: Run analysis daily or weekly
2. **Data Retention**: Configure appropriate retention period
3. **Alert Thresholds**: Set realistic thresholds to avoid alert fatigue
4. **Credentials Security**: Never commit `.env` file to version control
5. **Backup Data**: Regularly backup `data/` directory
6. **Review Recommendations**: Regularly review and act on recommendations

## Limitations

- **Mock Data**: When services are unavailable, the platform uses mock data for demonstration
- **Real-time Updates**: Cost data collection is not real-time; it depends on source API availability
- **Kubecost**: Requires Kubernetes cluster or Docker Compose setup
- **Infracost**: Requires Terraform infrastructure code

## Support

For issues or questions:
1. Check logs in `logs/finops.log`
2. Review configuration files
3. Verify service connectivity
4. Check this README for troubleshooting steps

## License

This project is provided as-is for cost management and FinOps purposes.

## Contributing

To contribute:
1. Follow the existing code structure
2. Add appropriate logging
3. Update documentation
4. Test thoroughly before submitting

---

**Note**: This platform is designed to work with mock data when actual services are unavailable, making it easy to test and demonstrate functionality without requiring all services to be configured.

