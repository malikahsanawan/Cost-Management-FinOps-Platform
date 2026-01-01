"""Cost data processing pipeline."""
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging
from src.config import settings, config

logger = logging.getLogger(__name__)


class CostDataProcessor:
    """Process and aggregate cost data from multiple sources."""
    
    def __init__(self, storage_path: str = "./data"):
        """Initialize data processor."""
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        (self.storage_path / "cost_data").mkdir(exist_ok=True)
        (self.storage_path / "recommendations").mkdir(exist_ok=True)
        (self.storage_path / "alerts").mkdir(exist_ok=True)
        
        logger.info(f"Data processor initialized with storage path: {self.storage_path}")
    
    def save_cost_data(
        self,
        source: str,
        data: Dict[str, Any],
        timestamp: Optional[datetime] = None
    ) -> str:
        """
        Save cost data to storage.
        
        Args:
            source: Data source (aws, kubecost, infracost)
            data: Cost data dictionary
            timestamp: Optional timestamp, defaults to now
            
        Returns:
            Path to saved file
        """
        if timestamp is None:
            timestamp = datetime.now()
        
        filename = f"{source}_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.storage_path / "cost_data" / filename
        
        cost_record = {
            'source': source,
            'timestamp': timestamp.isoformat(),
            'data': data
        }
        
        with open(filepath, 'w') as f:
            json.dump(cost_record, f, indent=2)
        
        logger.info(f"Saved cost data from {source} to {filepath}")
        return str(filepath)
    
    def load_cost_data(
        self,
        source: Optional[str] = None,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Load cost data from storage.
        
        Args:
            source: Optional source filter
            days: Number of days to look back
            
        Returns:
            List of cost data records
        """
        cost_data_dir = self.storage_path / "cost_data"
        cutoff_date = datetime.now() - timedelta(days=days)
        
        cost_records = []
        
        for filepath in cost_data_dir.glob("*.json"):
            try:
                with open(filepath, 'r') as f:
                    record = json.load(f)
                
                record_timestamp = datetime.fromisoformat(record['timestamp'])
                
                # Filter by source if provided
                if source and record['source'] != source:
                    continue
                
                # Filter by date
                if record_timestamp >= cutoff_date:
                    cost_records.append(record)
                    
            except Exception as e:
                logger.warning(f"Error loading {filepath}: {str(e)}")
        
        # Sort by timestamp
        cost_records.sort(key=lambda x: x['timestamp'])
        
        return cost_records
    
    def aggregate_cost_data(
        self,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Aggregate cost data from all sources.
        
        Args:
            days: Number of days to aggregate
            
        Returns:
            Aggregated cost data
        """
        all_data = self.load_cost_data(days=days)
        
        aggregated = {
            'aws': {
                'total_cost': 0.0,
                'service_costs': {},
                'records_count': 0
            },
            'kubecost': {
                'total_cost': 0.0,
                'namespace_costs': {},
                'records_count': 0
            },
            'infracost': {
                'total_cost': 0.0,
                'resource_costs': {},
                'records_count': 0
            },
            'total_cost': 0.0,
            'period_days': days
        }
        
        for record in all_data:
            source = record['source']
            data = record['data']
            
            if source == 'aws':
                aggregated['aws']['records_count'] += 1
                # Extract cost from AWS data structure
                if isinstance(data, dict) and 'ResultsByTime' in data:
                    for result in data['ResultsByTime']:
                        for group in result.get('Groups', []):
                            service = group['Keys'][0]
                            amount = float(group['Metrics']['BlendedCost']['Amount'])
                            aggregated['aws']['total_cost'] += amount
                            aggregated['aws']['service_costs'][service] = \
                                aggregated['aws']['service_costs'].get(service, 0) + amount
            
            elif source == 'kubecost':
                aggregated['kubecost']['records_count'] += 1
                # Extract cost from Kubecost data structure
                if isinstance(data, dict):
                    if 'data' in data:
                        for item in data.get('data', []):
                            if isinstance(item, dict):
                                cost = item.get('totalCost', 0)
                                aggregated['kubecost']['total_cost'] += cost
                                namespace = item.get('name', 'unknown')
                                aggregated['kubecost']['namespace_costs'][namespace] = \
                                    aggregated['kubecost']['namespace_costs'].get(namespace, 0) + cost
            
            elif source == 'infracost':
                aggregated['infracost']['records_count'] += 1
                # Extract cost from Infracost data structure
                if isinstance(data, dict):
                    total_cost_str = data.get('totalMonthlyCost', '0')
                    total_cost_str = total_cost_str.replace('$', '').replace(',', '')
                    try:
                        cost = float(total_cost_str)
                        aggregated['infracost']['total_cost'] += cost
                    except (ValueError, TypeError):
                        pass
        
        aggregated['total_cost'] = (
            aggregated['aws']['total_cost'] +
            aggregated['kubecost']['total_cost'] +
            aggregated['infracost']['total_cost']
        )
        
        return aggregated
    
    def save_recommendation(
        self,
        recommendation: Dict[str, Any]
    ) -> str:
        """
        Save a recommendation.
        
        Args:
            recommendation: Recommendation dictionary
            
        Returns:
            Path to saved file
        """
        timestamp = datetime.now()
        filename = f"recommendation_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.storage_path / "recommendations" / filename
        
        recommendation_record = {
            'timestamp': timestamp.isoformat(),
            'recommendation': recommendation
        }
        
        with open(filepath, 'w') as f:
            json.dump(recommendation_record, f, indent=2)
        
        logger.info(f"Saved recommendation to {filepath}")
        return str(filepath)
    
    def save_alert(
        self,
        alert: Dict[str, Any]
    ) -> str:
        """
        Save an alert.
        
        Args:
            alert: Alert dictionary
            
        Returns:
            Path to saved file
        """
        timestamp = datetime.now()
        filename = f"alert_{timestamp.strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.storage_path / "alerts" / filename
        
        alert_record = {
            'timestamp': timestamp.isoformat(),
            'alert': alert
        }
        
        with open(filepath, 'w') as f:
            json.dump(alert_record, f, indent=2)
        
        logger.info(f"Saved alert to {filepath}")
        return str(filepath)
    
    def cleanup_old_data(
        self,
        retention_days: Optional[int] = None
    ):
        """
        Clean up old data files.
        
        Args:
            retention_days: Number of days to retain, defaults to config value
        """
        if retention_days is None:
            retention_days = settings.data_retention_days
        
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        for subdir in ['cost_data', 'recommendations', 'alerts']:
            dir_path = self.storage_path / subdir
            for filepath in dir_path.glob("*.json"):
                try:
                    file_time = datetime.fromtimestamp(filepath.stat().st_mtime)
                    if file_time < cutoff_date:
                        filepath.unlink()
                        logger.debug(f"Deleted old file: {filepath}")
                except Exception as e:
                    logger.warning(f"Error deleting {filepath}: {str(e)}")
        
        logger.info(f"Cleaned up data older than {retention_days} days")

