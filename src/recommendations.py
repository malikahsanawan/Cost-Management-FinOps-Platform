"""Cost optimization recommendations engine."""
from typing import Dict, List, Any
from datetime import datetime, timedelta
import logging
from src.data_processor import CostDataProcessor
from src.config import settings, config

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """Generate cost optimization recommendations."""
    
    def __init__(self, data_processor: CostDataProcessor):
        """Initialize recommendation engine."""
        self.data_processor = data_processor
        self.rules_config = config.get('recommendations', {}).get('rules', [])
        logger.info("Recommendation engine initialized")
    
    def generate_recommendations(
        self,
        cost_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Generate cost optimization recommendations.
        
        Args:
            cost_data: Aggregated cost data
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        # Check each rule
        for rule in self.rules_config:
            if not rule.get('enabled', True):
                continue
            
            rule_name = rule.get('name', '')
            
            if rule_name == 'idle_resources':
                recs = self._check_idle_resources(cost_data, rule)
                recommendations.extend(recs)
            
            elif rule_name == 'oversized_instances':
                recs = self._check_oversized_instances(cost_data, rule)
                recommendations.extend(recs)
            
            elif rule_name == 'unused_resources':
                recs = self._check_unused_resources(cost_data, rule)
                recommendations.extend(recs)
        
        # Additional recommendations based on cost analysis
        recommendations.extend(self._analyze_cost_trends(cost_data))
        recommendations.extend(self._suggest_rightsizing(cost_data))
        
        # Save recommendations
        for rec in recommendations:
            self.data_processor.save_recommendation(rec)
        
        logger.info(f"Generated {len(recommendations)} recommendations")
        return recommendations
    
    def _check_idle_resources(
        self,
        cost_data: Dict[str, Any],
        rule: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Check for idle resources."""
        recommendations = []
        threshold_days = rule.get('threshold_days', 7)
        
        # Check AWS services with low usage
        aws_data = cost_data.get('aws', {})
        for service, cost in aws_data.get('service_costs', {}).items():
            if cost > 0 and cost < 10:  # Low cost might indicate idle
                recommendations.append({
                    'type': 'idle_resource',
                    'severity': 'medium',
                    'source': 'aws',
                    'resource': service,
                    'description': f"AWS service '{service}' has low cost ({cost:.2f}), may be idle",
                    'suggestion': f"Review if {service} is still needed. Consider stopping or removing if unused.",
                    'estimated_savings': cost * 0.8,  # Estimate 80% savings if removed
                    'rule': 'idle_resources'
                })
        
        # Check Kubecost namespaces with low cost
        kubecost_data = cost_data.get('kubecost', {})
        for namespace, cost in kubecost_data.get('namespace_costs', {}).items():
            if cost > 0 and cost < 5:
                recommendations.append({
                    'type': 'idle_resource',
                    'severity': 'medium',
                    'source': 'kubecost',
                    'resource': namespace,
                    'description': f"Kubernetes namespace '{namespace}' has low cost ({cost:.2f}), may be idle",
                    'suggestion': f"Review if namespace {namespace} is still needed. Consider cleanup if unused.",
                    'estimated_savings': cost * 0.8,
                    'rule': 'idle_resources'
                })
        
        return recommendations
    
    def _check_oversized_instances(
        self,
        cost_data: Dict[str, Any],
        rule: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Check for oversized instances."""
        recommendations = []
        utilization_threshold = rule.get('utilization_threshold', 30)
        
        # This would typically require utilization metrics
        # For now, we'll generate recommendations based on high cost services
        aws_data = cost_data.get('aws', {})
        total_cost = aws_data.get('total_cost', 0)
        
        if total_cost > 0:
            for service, cost in aws_data.get('service_costs', {}).items():
                cost_percentage = (cost / total_cost) * 100
                if cost_percentage > 20:  # Service using >20% of total cost
                    recommendations.append({
                        'type': 'oversized_instance',
                        'severity': 'high',
                        'source': 'aws',
                        'resource': service,
                        'description': f"AWS service '{service}' accounts for {cost_percentage:.1f}% of total cost",
                        'suggestion': f"Review {service} resource sizing. Consider rightsizing if utilization is low.",
                        'estimated_savings': cost * 0.2,  # Estimate 20% savings from rightsizing
                        'rule': 'oversized_instances'
                    })
        
        return recommendations
    
    def _check_unused_resources(
        self,
        cost_data: Dict[str, Any],
        rule: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Check for unused resources."""
        recommendations = []
        threshold_days = rule.get('threshold_days', 30)
        
        # Check for services with zero or very low cost over extended period
        aws_data = cost_data.get('aws', {})
        for service, cost in aws_data.get('service_costs', {}).items():
            if cost == 0:
                recommendations.append({
                    'type': 'unused_resource',
                    'severity': 'low',
                    'source': 'aws',
                    'resource': service,
                    'description': f"AWS service '{service}' has no cost, may be unused",
                    'suggestion': f"Verify if {service} is needed. Remove if unused to reduce management overhead.",
                    'estimated_savings': 0,  # No direct cost savings, but reduces complexity
                    'rule': 'unused_resources'
                })
        
        return recommendations
    
    def _analyze_cost_trends(
        self,
        cost_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Analyze cost trends and generate recommendations."""
        recommendations = []
        
        total_cost = cost_data.get('total_cost', 0)
        threshold = settings.cost_threshold_warning
        
        if total_cost > threshold:
            recommendations.append({
                'type': 'cost_optimization',
                'severity': 'high' if total_cost > settings.cost_threshold_critical else 'medium',
                'source': 'all',
                'resource': 'total_cost',
                'description': f"Total cost ({total_cost:.2f}) exceeds threshold ({threshold:.2f})",
                'suggestion': "Review all services and implement cost optimization strategies. Consider reserved instances, spot instances, or resource consolidation.",
                'estimated_savings': total_cost * 0.15,  # Estimate 15% savings from optimization
                'rule': 'cost_trend_analysis'
            })
        
        return recommendations
    
    def _suggest_rightsizing(
        self,
        cost_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Suggest rightsizing opportunities."""
        recommendations = []
        
        # Identify top cost drivers
        aws_data = cost_data.get('aws', {})
        service_costs = sorted(
            aws_data.get('service_costs', {}).items(),
            key=lambda x: x[1],
            reverse=True
        )[:5]  # Top 5 services
        
        for service, cost in service_costs:
            if cost > 100:  # Only for significant costs
                recommendations.append({
                    'type': 'rightsizing',
                    'severity': 'medium',
                    'source': 'aws',
                    'resource': service,
                    'description': f"Service '{service}' is a top cost driver ({cost:.2f})",
                    'suggestion': f"Analyze {service} resource utilization. Consider downsizing if utilization is consistently below 50%.",
                    'estimated_savings': cost * 0.25,  # Estimate 25% savings from rightsizing
                    'rule': 'rightsizing_suggestion'
                })
        
        return recommendations
    
    def get_recommendations_summary(
        self,
        recommendations: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Get summary of recommendations.
        
        Args:
            recommendations: List of recommendations
            
        Returns:
            Summary dictionary
        """
        total_savings = sum(rec.get('estimated_savings', 0) for rec in recommendations)
        
        by_severity = {
            'high': [r for r in recommendations if r.get('severity') == 'high'],
            'medium': [r for r in recommendations if r.get('severity') == 'medium'],
            'low': [r for r in recommendations if r.get('severity') == 'low']
        }
        
        by_type = {}
        for rec in recommendations:
            rec_type = rec.get('type', 'unknown')
            by_type[rec_type] = by_type.get(rec_type, 0) + 1
        
        return {
            'total_recommendations': len(recommendations),
            'total_estimated_savings': total_savings,
            'by_severity': {
                'high': len(by_severity['high']),
                'medium': len(by_severity['medium']),
                'low': len(by_severity['low'])
            },
            'by_type': by_type,
            'recommendations': recommendations
        }

