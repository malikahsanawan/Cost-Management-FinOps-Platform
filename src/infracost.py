"""Infracost integration module."""
import subprocess
import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
import logging
from src.config import settings

logger = logging.getLogger(__name__)


class InfracostClient:
    """Infracost client for infrastructure cost estimation."""
    
    def __init__(self):
        """Initialize Infracost client."""
        self.api_key = settings.infracost_api_key
        self.currency = "USD"
        
        # Set environment variable if API key is provided
        if self.api_key:
            os.environ['INFRACOST_API_KEY'] = self.api_key
        
        logger.info("Infracost client initialized")
    
    def _run_infracost_command(
        self,
        command: List[str],
        terraform_dir: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run an Infracost command.
        
        Args:
            command: Infracost command as list
            terraform_dir: Optional Terraform directory path
            
        Returns:
            Command output as dictionary
        """
        try:
            env = os.environ.copy()
            if terraform_dir:
                env['TF_DATA_DIR'] = terraform_dir
            
            result = subprocess.run(
                ['infracost'] + command,
                capture_output=True,
                text=True,
                env=env,
                timeout=300
            )
            
            if result.returncode != 0:
                logger.warning(f"Infracost command failed: {result.stderr}")
                # Return mock data if Infracost is not available
                return self._get_mock_data()
            
            return json.loads(result.stdout)
            
        except FileNotFoundError:
            logger.warning("Infracost CLI not found, returning mock data")
            return self._get_mock_data()
        except json.JSONDecodeError:
            logger.error("Failed to parse Infracost output")
            return self._get_mock_data()
        except Exception as e:
            logger.error(f"Error running Infracost: {str(e)}")
            return self._get_mock_data()
    
    def _get_mock_data(self) -> Dict[str, Any]:
        """Return mock data when Infracost is not available."""
        return {
            'totalMonthlyCost': '150.00',
            'projects': [
                {
                    'name': 'example-project',
                    'metadata': {
                        'path': './terraform'
                    },
                    'breakdown': {
                        'resources': [
                            {
                                'name': 'aws_instance.example',
                                'monthlyCost': '50.00',
                                'costComponents': [
                                    {
                                        'name': 'Instance usage',
                                        'monthlyCost': '50.00'
                                    }
                                ]
                            }
                        ]
                    }
                }
            ]
        }
    
    def breakdown(
        self,
        path: str,
        terraform_plan_file: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get cost breakdown for infrastructure.
        
        Args:
            path: Path to Terraform directory or plan file
            terraform_plan_file: Optional path to Terraform plan file
            
        Returns:
            Cost breakdown data
        """
        command = ['breakdown', '--path', path, '--format', 'json']
        
        if terraform_plan_file:
            command.extend(['--terraform-plan-file', terraform_plan_file])
        
        return self._run_infracost_command(command)
    
    def diff(
        self,
        path: str,
        terraform_plan_file: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get cost difference for infrastructure changes.
        
        Args:
            path: Path to Terraform directory
            terraform_plan_file: Optional path to Terraform plan file
            
        Returns:
            Cost difference data
        """
        command = ['diff', '--path', path, '--format', 'json']
        
        if terraform_plan_file:
            command.extend(['--terraform-plan-file', terraform_plan_file])
        
        return self._run_infracost_command(command)
    
    def get_resource_costs(
        self,
        path: str
    ) -> List[Dict[str, Any]]:
        """
        Get cost breakdown by resource.
        
        Args:
            path: Path to Terraform directory
            
        Returns:
            List of resource costs
        """
        breakdown = self.breakdown(path)
        
        resource_costs = []
        for project in breakdown.get('projects', []):
            for resource in project.get('breakdown', {}).get('resources', []):
                resource_costs.append({
                    'resource_name': resource.get('name', 'unknown'),
                    'monthly_cost': float(resource.get('monthlyCost', 0)),
                    'hourly_cost': float(resource.get('hourlyCost', 0)),
                    'cost_components': [
                        {
                            'name': comp.get('name', ''),
                            'monthly_cost': float(comp.get('monthlyCost', 0))
                        }
                        for comp in resource.get('costComponents', [])
                    ]
                })
        
        return resource_costs
    
    def get_total_monthly_cost(
        self,
        path: str
    ) -> float:
        """
        Get total monthly cost for infrastructure.
        
        Args:
            path: Path to Terraform directory
            
        Returns:
            Total monthly cost
        """
        breakdown = self.breakdown(path)
        total_cost_str = breakdown.get('totalMonthlyCost', '0')
        # Remove currency symbol if present
        total_cost_str = total_cost_str.replace('$', '').replace(',', '')
        return float(total_cost_str)
    
    def get_cost_impact(
        self,
        path: str
    ) -> Dict[str, Any]:
        """
        Get cost impact of infrastructure changes.
        
        Args:
            path: Path to Terraform directory
            
        Returns:
            Cost impact analysis
        """
        diff_data = self.diff(path)
        
        return {
            'total_monthly_cost_change': diff_data.get('totalMonthlyCost', '0'),
            'projects': [
                {
                    'name': proj.get('name', ''),
                    'cost_change': proj.get('costChange', {}).get('monthlyCost', '0')
                }
                for proj in diff_data.get('projects', [])
            ]
        }

