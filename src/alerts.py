"""Alerting system for cost management."""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from src.data_processor import CostDataProcessor
from src.config import settings, config

logger = logging.getLogger(__name__)


class AlertManager:
    """Manage cost alerts and notifications."""
    
    def __init__(self, data_processor: CostDataProcessor):
        """Initialize alert manager."""
        self.data_processor = data_processor
        self.alert_config = config.get('alerts', {})
        self.rules_config = self.alert_config.get('rules', [])
        logger.info("Alert manager initialized")
    
    def check_and_alert(
        self,
        cost_data: Dict[str, Any],
        previous_cost_data: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Check cost data and generate alerts.
        
        Args:
            cost_data: Current cost data
            previous_cost_data: Previous cost data for comparison
            
        Returns:
            List of generated alerts
        """
        alerts = []
        
        # Check each alert rule
        for rule in self.rules_config:
            if not rule.get('enabled', True):
                continue
            
            rule_name = rule.get('name', '')
            
            if rule_name == 'cost_spike':
                alert = self._check_cost_spike(cost_data, previous_cost_data, rule)
                if alert:
                    alerts.append(alert)
            
            elif rule_name == 'budget_exceeded':
                alert = self._check_budget_exceeded(cost_data, rule)
                if alert:
                    alerts.append(alert)
            
            elif rule_name == 'anomaly_detection':
                alert = self._check_anomaly(cost_data, previous_cost_data, rule)
                if alert:
                    alerts.append(alert)
        
        # Send alerts
        for alert in alerts:
            self._send_alert(alert)
            self.data_processor.save_alert(alert)
        
        logger.info(f"Generated {len(alerts)} alerts")
        return alerts
    
    def _check_cost_spike(
        self,
        cost_data: Dict[str, Any],
        previous_cost_data: Optional[Dict[str, Any]],
        rule: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Check for cost spikes."""
        if previous_cost_data is None:
            return None
        
        threshold_percent = rule.get('threshold_percent', 50)
        
        current_total = cost_data.get('total_cost', 0)
        previous_total = previous_cost_data.get('total_cost', 0)
        
        if previous_total == 0:
            return None
        
        increase_percent = ((current_total - previous_total) / previous_total) * 100
        
        if increase_percent >= threshold_percent:
            return {
                'type': 'cost_spike',
                'severity': 'high',
                'timestamp': datetime.now().isoformat(),
                'message': f"Cost spike detected: {increase_percent:.1f}% increase",
                'details': {
                    'current_cost': current_total,
                    'previous_cost': previous_total,
                    'increase_amount': current_total - previous_total,
                    'increase_percent': increase_percent,
                    'threshold': threshold_percent
                },
                'recommendation': "Investigate the cause of the cost spike. Check for new resources, increased usage, or pricing changes."
            }
        
        return None
    
    def _check_budget_exceeded(
        self,
        cost_data: Dict[str, Any],
        rule: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Check if budget is exceeded."""
        total_cost = cost_data.get('total_cost', 0)
        budget_threshold = settings.cost_threshold_critical
        
        if total_cost > budget_threshold:
            return {
                'type': 'budget_exceeded',
                'severity': 'critical',
                'timestamp': datetime.now().isoformat(),
                'message': f"Budget exceeded: ${total_cost:.2f} > ${budget_threshold:.2f}",
                'details': {
                    'current_cost': total_cost,
                    'budget_threshold': budget_threshold,
                    'exceeded_by': total_cost - budget_threshold
                },
                'recommendation': "Immediate action required. Review and optimize costs. Consider stopping non-essential resources."
            }
        
        return None
    
    def _check_anomaly(
        self,
        cost_data: Dict[str, Any],
        previous_cost_data: Optional[Dict[str, Any]],
        rule: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Check for cost anomalies."""
        if previous_cost_data is None:
            return None
        
        current_total = cost_data.get('total_cost', 0)
        previous_total = previous_cost_data.get('total_cost', 0)
        
        if previous_total == 0:
            return None
        
        # Simple anomaly detection: significant deviation from previous
        deviation = abs(current_total - previous_total) / previous_total * 100
        
        # Check for unusual patterns in service costs
        aws_current = cost_data.get('aws', {}).get('service_costs', {})
        aws_previous = previous_cost_data.get('aws', {}).get('service_costs', {})
        
        anomalies = []
        for service, cost in aws_current.items():
            prev_cost = aws_previous.get(service, 0)
            if prev_cost > 0:
                service_deviation = abs(cost - prev_cost) / prev_cost * 100
                if service_deviation > 30:  # 30% change in service cost
                    anomalies.append({
                        'service': service,
                        'current': cost,
                        'previous': prev_cost,
                        'deviation': service_deviation
                    })
        
        if anomalies or deviation > 25:
            return {
                'type': 'anomaly_detection',
                'severity': 'medium',
                'timestamp': datetime.now().isoformat(),
                'message': "Cost anomaly detected",
                'details': {
                    'total_deviation_percent': deviation,
                    'service_anomalies': anomalies
                },
                'recommendation': "Review the identified anomalies. This may indicate unexpected usage or configuration changes."
            }
        
        return None
    
    def _send_alert(self, alert: Dict[str, Any]):
        """Send alert through configured channels."""
        channels = self.alert_config.get('channels', [])
        
        for channel in channels:
            if not channel.get('enabled', False):
                continue
            
            channel_type = channel.get('type', '')
            
            if channel_type == 'console':
                self._send_console_alert(alert)
            
            elif channel_type == 'email':
                self._send_email_alert(alert)
            
            elif channel_type == 'webhook':
                self._send_webhook_alert(alert, channel.get('url', ''))
    
    def _send_console_alert(self, alert: Dict[str, Any]):
        """Send alert to console."""
        severity = alert.get('severity', 'info').upper()
        message = alert.get('message', '')
        timestamp = alert.get('timestamp', '')
        
        print(f"\n{'='*60}")
        print(f"[{severity}] ALERT: {message}")
        print(f"Time: {timestamp}")
        print(f"Details: {alert.get('details', {})}")
        print(f"Recommendation: {alert.get('recommendation', '')}")
        print(f"{'='*60}\n")
        
        logger.warning(f"Alert: {message}")
    
    def _send_email_alert(self, alert: Dict[str, Any]):
        """Send alert via email."""
        if not settings.alert_email_enabled:
            return
        
        try:
            msg = MIMEMultipart()
            msg['From'] = settings.alert_email_username
            msg['To'] = settings.alert_email_recipients
            msg['Subject'] = f"[FinOps Alert] {alert.get('message', 'Cost Alert')}"
            
            body = f"""
            Alert Type: {alert.get('type', 'unknown')}
            Severity: {alert.get('severity', 'unknown')}
            Time: {alert.get('timestamp', '')}
            
            Message: {alert.get('message', '')}
            
            Details:
            {alert.get('details', {})}
            
            Recommendation:
            {alert.get('recommendation', '')}
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(settings.alert_email_smtp_host, settings.alert_email_smtp_port)
            server.starttls()
            server.login(settings.alert_email_username, settings.alert_email_password)
            server.send_message(msg)
            server.quit()
            
            logger.info("Alert email sent successfully")
            
        except Exception as e:
            logger.error(f"Failed to send alert email: {str(e)}")
    
    def _send_webhook_alert(self, alert: Dict[str, Any], webhook_url: str):
        """Send alert via webhook."""
        if not webhook_url:
            return
        
        try:
            import requests
            response = requests.post(webhook_url, json=alert, timeout=10)
            response.raise_for_status()
            logger.info("Alert webhook sent successfully")
        except Exception as e:
            logger.error(f"Failed to send webhook alert: {str(e)}")

