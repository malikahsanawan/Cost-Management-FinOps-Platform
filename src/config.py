"""Configuration management for FinOps Platform."""
import os
import yaml
from pathlib import Path
from typing import Dict, Any

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class Settings:
    """Application settings."""
    
    def __init__(self):
        # AWS Configuration
        self.aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID", "")
        self.aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY", "")
        self.aws_region = os.getenv("AWS_REGION", "us-east-1")
        
        # Kubecost Configuration
        self.kubecost_api_url = os.getenv("KUBECOST_API_URL", "http://localhost:9090")
        self.kubecost_api_key = os.getenv("KUBECOST_API_KEY", "")
        
        # Infracost Configuration
        self.infracost_api_key = os.getenv("INFRACOST_API_KEY", "")
        self.infracost_cloud_pricing_api_endpoint = os.getenv(
            "INFRACOST_CLOUD_PRICING_API_ENDPOINT", 
            "https://pricing.api.infracost.io"
        )
        
        # Alert Configuration
        self.alert_email_enabled = os.getenv("ALERT_EMAIL_ENABLED", "false").lower() == "true"
        self.alert_email_smtp_host = os.getenv("ALERT_EMAIL_SMTP_HOST", "smtp.gmail.com")
        self.alert_email_smtp_port = int(os.getenv("ALERT_EMAIL_SMTP_PORT", "587"))
        self.alert_email_username = os.getenv("ALERT_EMAIL_USERNAME", "")
        self.alert_email_password = os.getenv("ALERT_EMAIL_PASSWORD", "")
        self.alert_email_recipients = os.getenv("ALERT_EMAIL_RECIPIENTS", "")
        
        # Cost Thresholds
        self.cost_threshold_warning = float(os.getenv("COST_THRESHOLD_WARNING", "1000"))
        self.cost_threshold_critical = float(os.getenv("COST_THRESHOLD_CRITICAL", "5000"))
        self.cost_increase_threshold_percent = float(os.getenv("COST_INCREASE_THRESHOLD_PERCENT", "20"))
        
        # Application Configuration
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.data_retention_days = int(os.getenv("DATA_RETENTION_DAYS", "90"))


def load_config() -> Dict[str, Any]:
    """Load configuration from YAML file."""
    config_path = Path(__file__).parent.parent / "config.yaml"
    if config_path.exists():
        with open(config_path, "r") as f:
            return yaml.safe_load(f)
    return {}


settings = Settings()
config = load_config()

