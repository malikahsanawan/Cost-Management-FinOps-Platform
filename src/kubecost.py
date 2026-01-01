"""Kubecost integration module."""
import requests
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging
from src.config import settings

logger = logging.getLogger(__name__)


class KubecostClient:
    """Kubecost API client."""
    
    def __init__(self):
        """Initialize Kubecost client."""
        self.base_url = settings.kubecost_api_url.rstrip('/')
        self.api_key = settings.kubecost_api_key
        self.session = requests.Session()
        
        if self.api_key:
            self.session.headers.update({
                'Authorization': f'Bearer {self.api_key}'
            })
        
        logger.info(f"Kubecost client initialized with URL: {self.base_url}")
    
    def _make_request(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Make a request to Kubecost API.
        
        Args:
            endpoint: API endpoint
            params: Query parameters
            
        Returns:
            API response as dictionary
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making request to {url}: {str(e)}")
            # Return mock data if Kubecost is not available
            logger.warning("Returning mock data as Kubecost is not available")
            return self._get_mock_data(endpoint)
    
    def _get_mock_data(self, endpoint: str) -> Dict[str, Any]:
        """Return mock data when Kubecost is not available."""
        if 'allocation' in endpoint:
            return {
                'data': [
                    {
                        'name': 'default/example-pod',
                        'cpuCost': 10.5,
                        'ramCost': 5.2,
                        'pvCost': 2.1,
                        'networkCost': 1.0,
                        'totalCost': 18.8
                    }
                ]
            }
        elif 'assets' in endpoint:
            return {
                'data': {
                    'total': {
                        'cpuCost': 50.0,
                        'ramCost': 30.0,
                        'pvCost': 20.0,
                        'networkCost': 10.0,
                        'totalCost': 110.0
                    }
                }
            }
        elif 'efficiency' in endpoint:
            return {
                'data': {
                    'cpu': 0.65,
                    'ram': 0.72,
                    'total': 0.68
                }
            }
        return {}
    
    def get_cost_allocation(
        self,
        window: str = "7d",
        aggregate: str = "pod"
    ) -> Dict[str, Any]:
        """
        Get cost allocation data from Kubecost.
        
        Args:
            window: Time window (e.g., "7d", "30d")
            aggregate: Aggregation level (pod, namespace, node, etc.)
            
        Returns:
            Cost allocation data
        """
        endpoint = "/model/allocation"
        params = {
            'window': window,
            'aggregate': aggregate
        }
        
        return self._make_request(endpoint, params)
    
    def get_asset_costs(
        self,
        window: str = "7d"
    ) -> Dict[str, Any]:
        """
        Get asset costs from Kubecost.
        
        Args:
            window: Time window
            
        Returns:
            Asset cost data
        """
        endpoint = "/model/assets"
        params = {
            'window': window
        }
        
        return self._make_request(endpoint, params)
    
    def get_efficiency(
        self,
        window: str = "7d"
    ) -> Dict[str, Any]:
        """
        Get cluster efficiency metrics.
        
        Args:
            window: Time window
            
        Returns:
            Efficiency metrics
        """
        endpoint = "/model/efficiency"
        params = {
            'window': window
        }
        
        return self._make_request(endpoint, params)
    
    def get_namespace_costs(
        self,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        Get cost breakdown by namespace.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            List of namespace cost data
        """
        window = f"{days}d"
        data = self.get_cost_allocation(window=window, aggregate="namespace")
        
        namespace_costs = []
        for item in data.get('data', []):
            namespace_costs.append({
                'namespace': item.get('name', 'unknown'),
                'cpu_cost': item.get('cpuCost', 0),
                'ram_cost': item.get('ramCost', 0),
                'pv_cost': item.get('pvCost', 0),
                'network_cost': item.get('networkCost', 0),
                'total_cost': item.get('totalCost', 0)
            })
        
        return namespace_costs
    
    def get_pod_costs(
        self,
        namespace: Optional[str] = None,
        days: int = 7
    ) -> List[Dict[str, Any]]:
        """
        Get cost breakdown by pod.
        
        Args:
            namespace: Optional namespace filter
            days: Number of days to analyze
            
        Returns:
            List of pod cost data
        """
        window = f"{days}d"
        data = self.get_cost_allocation(window=window, aggregate="pod")
        
        pod_costs = []
        for item in data.get('data', []):
            pod_name = item.get('name', 'unknown')
            
            # Filter by namespace if provided
            if namespace and namespace not in pod_name:
                continue
            
            pod_costs.append({
                'pod': pod_name,
                'cpu_cost': item.get('cpuCost', 0),
                'ram_cost': item.get('ramCost', 0),
                'pv_cost': item.get('pvCost', 0),
                'network_cost': item.get('networkCost', 0),
                'total_cost': item.get('totalCost', 0)
            })
        
        return pod_costs
    
    def get_total_cluster_cost(
        self,
        days: int = 7
    ) -> float:
        """
        Get total cluster cost.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Total cost
        """
        data = self.get_asset_costs(window=f"{days}d")
        total = data.get('data', {}).get('total', {})
        return total.get('totalCost', 0.0)

