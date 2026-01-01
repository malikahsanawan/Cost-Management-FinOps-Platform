"""AWS Cost Explorer integration module."""
import boto3
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import logging
from src.config import settings

logger = logging.getLogger(__name__)


class AWSCostExplorer:
    """AWS Cost Explorer API client."""
    
    def __init__(self):
        """Initialize AWS Cost Explorer client."""
        self.client = boto3.client(
            'ce',
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region
        )
        logger.info("AWS Cost Explorer client initialized")
    
    def get_cost_and_usage(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        granularity: str = "DAILY",
        metrics: List[str] = None
    ) -> Dict[str, Any]:
        """
        Get cost and usage data from AWS Cost Explorer.
        
        Args:
            start_date: Start date for cost data
            end_date: End date for cost data
            granularity: DAILY or MONTHLY
            metrics: List of metrics to retrieve
            
        Returns:
            Dictionary containing cost and usage data
        """
        if metrics is None:
            metrics = ["BlendedCost", "UnblendedCost", "UsageQuantity"]
        
        if end_date is None:
            end_date = datetime.now()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        try:
            response = self.client.get_cost_and_usage(
                TimePeriod={
                    'Start': start_date.strftime('%Y-%m-%d'),
                    'End': end_date.strftime('%Y-%m-%d')
                },
                Granularity=granularity,
                Metrics=metrics,
                GroupBy=[
                    {'Type': 'DIMENSION', 'Key': 'SERVICE'},
                ]
            )
            
            logger.info(f"Retrieved cost data from {start_date} to {end_date}")
            return response
            
        except Exception as e:
            logger.error(f"Error retrieving cost data: {str(e)}")
            raise
    
    def get_cost_by_service(
        self,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        """
        Get cost breakdown by AWS service.
        
        Args:
            days: Number of days to look back
            
        Returns:
            List of service cost data
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        response = self.get_cost_and_usage(start_date, end_date)
        
        service_costs = []
        for result in response.get('ResultsByTime', []):
            for group in result.get('Groups', []):
                service = group['Keys'][0]
                amount = float(group['Metrics']['BlendedCost']['Amount'])
                unit = group['Metrics']['BlendedCost']['Unit']
                
                service_costs.append({
                    'service': service,
                    'amount': amount,
                    'unit': unit,
                    'date': result['TimePeriod']['Start']
                })
        
        return service_costs
    
    def get_total_cost(
        self,
        days: int = 30
    ) -> float:
        """
        Get total cost for the specified period.
        
        Args:
            days: Number of days to look back
            
        Returns:
            Total cost
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        response = self.get_cost_and_usage(start_date, end_date)
        
        total_cost = 0.0
        for result in response.get('ResultsByTime', []):
            for group in result.get('Groups', []):
                amount = float(group['Metrics']['BlendedCost']['Amount'])
                total_cost += amount
        
        return total_cost
    
    def get_cost_trends(
        self,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get cost trends over time.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dictionary with trend analysis
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        response = self.get_cost_and_usage(start_date, end_date, granularity="DAILY")
        
        daily_costs = []
        for result in response.get('ResultsByTime', []):
            daily_total = 0.0
            for group in result.get('Groups', []):
                amount = float(group['Metrics']['BlendedCost']['Amount'])
                daily_total += amount
            
            daily_costs.append({
                'date': result['TimePeriod']['Start'],
                'cost': daily_total
            })
        
        if len(daily_costs) < 2:
            return {
                'trend': 'insufficient_data',
                'average_daily_cost': daily_costs[0]['cost'] if daily_costs else 0,
                'total_cost': sum(d['cost'] for d in daily_costs)
            }
        
        # Calculate trend
        recent_avg = sum(d['cost'] for d in daily_costs[-7:]) / 7
        previous_avg = sum(d['cost'] for d in daily_costs[:-7]) / (len(daily_costs) - 7) if len(daily_costs) > 7 else recent_avg
        
        trend_percent = ((recent_avg - previous_avg) / previous_avg * 100) if previous_avg > 0 else 0
        
        return {
            'trend': 'increasing' if trend_percent > 0 else 'decreasing',
            'trend_percent': abs(trend_percent),
            'average_daily_cost': recent_avg,
            'total_cost': sum(d['cost'] for d in daily_costs),
            'daily_costs': daily_costs
        }

