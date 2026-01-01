# Quick Start Guide - FinOps Platform

This guide will help you get the FinOps Platform up and running quickly.

## Prerequisites Check

```bash
python3 --version  # Should be 3.8 or higher
docker --version    # Optional, for Kubecost
docker-compose --version  # Optional, for Kubecost
```

## Step 1: Setup (Choose One Method)

### Method A: Automated Setup (Recommended)

```bash
cd /home/champ/site/folder-26
chmod +x setup.sh
./setup.sh
```

### Method B: Manual Setup

```bash
cd /home/champ/site/folder-26

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir -p data/cost_data data/recommendations data/alerts logs
```

## Step 2: Configure (Optional)

The platform works with mock data by default, so configuration is optional for testing.

If you have AWS credentials, edit `.env`:

```bash
nano .env  # or use your preferred editor
```

Add your AWS credentials:
```
AWS_ACCESS_KEY_ID=your_key_here
AWS_SECRET_ACCESS_KEY=your_secret_here
AWS_REGION=us-east-1
```

## Step 3: Test

Run the test suite to verify everything works:

```bash
python3 test_platform.py
```

You should see:
```
✓ Config module
✓ AWS Cost Explorer module
✓ Kubecost module
...
All tests passed! ✓
```

## Step 4: Run

### Basic Run (Uses Mock Data)

```bash
python3 src/main.py --days 7
```

This will:
1. Collect cost data (using mock data if services unavailable)
2. Process and aggregate the data
3. Generate recommendations
4. Check for alerts
5. Display a summary

### With Real AWS Data

If you've configured AWS credentials:

```bash
python3 src/main.py --days 30
```

### Start Kubecost (Optional)

If you want to use Kubecost:

```bash
docker-compose up -d
```

Wait for services to start, then run:

```bash
python3 src/main.py
```

## Understanding the Output

When you run the platform, you'll see:

```
============================================================
Starting Full FinOps Analysis
============================================================
Collecting cost data for the last 7 days...
Collecting AWS Cost Explorer data...
Collecting Kubecost data...
Processing and analyzing cost data...
============================================================
FinOps Analysis Complete
============================================================

============================================================
FINOPS ANALYSIS SUMMARY
============================================================

Total Cost: $1820.00
  - AWS: $1500.00
  - Kubecost: $320.00
  - Infracost: $0.00

Recommendations: 5
  Estimated Savings: $450.00
  High Priority: 1
  Medium Priority: 3
  Low Priority: 1

Alerts: 1
  - [HIGH] Cost spike detected: 50.0% increase
============================================================
```

## Common Issues

### "ModuleNotFoundError"

If you see import errors:

```bash
pip install -r requirements.txt
```

Or if you have permission issues:

```bash
pip install --user -r requirements.txt
```

### "No module named 'src'"

Make sure you're running from the project root:

```bash
cd /home/champ/site/folder-26
python3 src/main.py
```

### Kubecost Connection Errors

This is normal if Kubecost isn't running. The platform will use mock data.

To start Kubecost:

```bash
docker-compose up -d
```

### AWS Credential Errors

If you don't have AWS credentials, the platform will skip AWS data collection and use mock data. This is fine for testing.

## Next Steps

1. **Review Recommendations**: Check the `data/recommendations/` directory for detailed recommendations
2. **Check Alerts**: Review `data/alerts/` for any cost alerts
3. **Configure Alerts**: Edit `config.yaml` to customize alert thresholds
4. **Schedule Regular Runs**: Set up a cron job to run analysis regularly

## Getting Help

- Check `logs/finops.log` for detailed logs
- Review `config.yaml` for configuration options
- See the main `README.md` for detailed documentation

