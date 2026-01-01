"""Main application entry point for FinOps Platform."""
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

from src.config import settings, config
from src.aws_cost_explorer import AWSCostExplorer
from src.kubecost import KubecostClient
from src.infracost import InfracostClient
from src.data_processor import CostDataProcessor
from src.recommendations import RecommendationEngine
from src.alerts import AlertManager

# Configure logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format=config.get('logging', {}).get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s'),
    handlers=[
        logging.FileHandler(log_dir / "finops.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class FinOpsPlatform:
    """Main FinOps Platform application."""
    
    def __init__(self):
        """Initialize the platform."""
        logger.info("Initializing FinOps Platform...")
        
        # Initialize clients
        self.aws_client = None
        self.kubecost_client = None
        self.infracost_client = None
        
        if config.get('aws', {}).get('cost_explorer', {}).get('enabled', True):
            try:
                self.aws_client = AWSCostExplorer()
            except Exception as e:
                logger.warning(f"Failed to initialize AWS Cost Explorer: {str(e)}")
        
        if config.get('kubecost', {}).get('enabled', True):
            try:
                self.kubecost_client = KubecostClient()
            except Exception as e:
                logger.warning(f"Failed to initialize Kubecost client: {str(e)}")
        
        if config.get('infracost', {}).get('enabled', True):
            try:
                self.infracost_client = InfracostClient()
            except Exception as e:
                logger.warning(f"Failed to initialize Infracost client: {str(e)}")
        
        # Initialize data processor and engines
        storage_path = config.get('data_processing', {}).get('storage_path', './data')
        self.data_processor = CostDataProcessor(storage_path=storage_path)
        self.recommendation_engine = RecommendationEngine(self.data_processor)
        self.alert_manager = AlertManager(self.data_processor)
        
        logger.info("FinOps Platform initialized successfully")
    
    def collect_cost_data(self, days: int = 30) -> dict:
        """
        Collect cost data from all sources.
        
        Args:
            days: Number of days to collect data for
            
        Returns:
            Dictionary with collected data
        """
        logger.info(f"Collecting cost data for the last {days} days...")
        
        collected_data = {
            'timestamp': datetime.now().isoformat(),
            'aws': None,
            'kubecost': None,
            'infracost': None
        }
        
        # Collect AWS data
        if self.aws_client:
            try:
                logger.info("Collecting AWS Cost Explorer data...")
                aws_data = self.aws_client.get_cost_by_service(days=days)
                cost_trends = self.aws_client.get_cost_trends(days=days)
                
                aws_result = {
                    'service_costs': aws_data,
                    'trends': cost_trends,
                    'total_cost': self.aws_client.get_total_cost(days=days)
                }
                
                collected_data['aws'] = aws_result
                self.data_processor.save_cost_data('aws', aws_result)
                logger.info("AWS data collected successfully")
                
            except Exception as e:
                logger.error(f"Error collecting AWS data: {str(e)}")
        
        # Collect Kubecost data
        if self.kubecost_client:
            try:
                logger.info("Collecting Kubecost data...")
                namespace_costs = self.kubecost_client.get_namespace_costs(days=days)
                total_cluster_cost = self.kubecost_client.get_total_cluster_cost(days=days)
                efficiency = self.kubecost_client.get_efficiency(window=f"{days}d")
                
                kubecost_result = {
                    'namespace_costs': namespace_costs,
                    'total_cluster_cost': total_cluster_cost,
                    'efficiency': efficiency
                }
                
                collected_data['kubecost'] = kubecost_result
                self.data_processor.save_cost_data('kubecost', kubecost_result)
                logger.info("Kubecost data collected successfully")
                
            except Exception as e:
                logger.error(f"Error collecting Kubecost data: {str(e)}")
        
        # Collect Infracost data (if Terraform path provided)
        if self.infracost_client:
            try:
                logger.info("Collecting Infracost data...")
                # Note: This requires a Terraform directory
                # For demo purposes, we'll skip if no path is provided
                logger.info("Infracost data collection skipped (requires Terraform directory)")
                
            except Exception as e:
                logger.error(f"Error collecting Infracost data: {str(e)}")
        
        return collected_data
    
    def process_and_analyze(self, days: int = 30) -> dict:
        """
        Process collected data and generate recommendations and alerts.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Analysis results
        """
        logger.info("Processing and analyzing cost data...")
        
        # Aggregate cost data
        aggregated_data = self.data_processor.aggregate_cost_data(days=days)
        
        # Load previous data for comparison
        previous_data = self.data_processor.load_cost_data(days=days * 2)
        previous_aggregated = None
        if len(previous_data) > 0:
            # Get the most recent previous aggregation
            previous_aggregated = self.data_processor.aggregate_cost_data(days=days)
        
        # Generate recommendations
        recommendations = []
        if config.get('recommendations', {}).get('enabled', True):
            recommendations = self.recommendation_engine.generate_recommendations(aggregated_data)
            rec_summary = self.recommendation_engine.get_recommendations_summary(recommendations)
        else:
            rec_summary = {}
        
        # Generate alerts
        alerts = []
        if config.get('alerts', {}).get('enabled', True):
            alerts = self.alert_manager.check_and_alert(aggregated_data, previous_aggregated)
        
        return {
            'aggregated_cost_data': aggregated_data,
            'recommendations': rec_summary,
            'alerts': alerts,
            'timestamp': datetime.now().isoformat()
        }
    
    def run_full_analysis(self, days: int = 30) -> dict:
        """
        Run complete analysis: collect data, process, and generate insights.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Complete analysis results
        """
        logger.info("="*60)
        logger.info("Starting Full FinOps Analysis")
        logger.info("="*60)
        
        # Collect data
        collected_data = self.collect_cost_data(days=days)
        
        # Process and analyze
        analysis = self.process_and_analyze(days=days)
        
        # Combine results
        results = {
            'collected_data': collected_data,
            'analysis': analysis,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info("="*60)
        logger.info("FinOps Analysis Complete")
        logger.info("="*60)
        
        return results
    
    def cleanup_old_data(self):
        """Clean up old data files."""
        logger.info("Cleaning up old data...")
        self.data_processor.cleanup_old_data()
        logger.info("Data cleanup complete")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='FinOps Platform - Cost Management & Optimization')
    parser.add_argument(
        '--days',
        type=int,
        default=30,
        help='Number of days to analyze (default: 30)'
    )
    parser.add_argument(
        '--collect-only',
        action='store_true',
        help='Only collect data, do not analyze'
    )
    parser.add_argument(
        '--analyze-only',
        action='store_true',
        help='Only analyze existing data, do not collect'
    )
    parser.add_argument(
        '--cleanup',
        action='store_true',
        help='Clean up old data files'
    )
    
    args = parser.parse_args()
    
    # Initialize platform
    platform = FinOpsPlatform()
    
    if args.cleanup:
        platform.cleanup_old_data()
        return
    
    if args.collect_only:
        platform.collect_cost_data(days=args.days)
    elif args.analyze_only:
        platform.process_and_analyze(days=args.days)
    else:
        # Full analysis
        results = platform.run_full_analysis(days=args.days)
        
        # Print summary
        print("\n" + "="*60)
        print("FINOPS ANALYSIS SUMMARY")
        print("="*60)
        
        analysis = results['analysis']
        aggregated = analysis['aggregated_cost_data']
        
        print(f"\nTotal Cost: ${aggregated.get('total_cost', 0):.2f}")
        print(f"  - AWS: ${aggregated.get('aws', {}).get('total_cost', 0):.2f}")
        print(f"  - Kubecost: ${aggregated.get('kubecost', {}).get('total_cost', 0):.2f}")
        print(f"  - Infracost: ${aggregated.get('infracost', {}).get('total_cost', 0):.2f}")
        
        recs = analysis.get('recommendations', {})
        if recs:
            print(f"\nRecommendations: {recs.get('total_recommendations', 0)}")
            print(f"  Estimated Savings: ${recs.get('total_estimated_savings', 0):.2f}")
            print(f"  High Priority: {recs.get('by_severity', {}).get('high', 0)}")
            print(f"  Medium Priority: {recs.get('by_severity', {}).get('medium', 0)}")
            print(f"  Low Priority: {recs.get('by_severity', {}).get('low', 0)}")
        
        alerts = analysis.get('alerts', [])
        if alerts:
            print(f"\nAlerts: {len(alerts)}")
            for alert in alerts:
                print(f"  - [{alert.get('severity', 'unknown').upper()}] {alert.get('message', '')}")
        
        print("\n" + "="*60)


if __name__ == "__main__":
    main()

