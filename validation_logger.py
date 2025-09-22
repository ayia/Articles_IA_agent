"""
Logger pour enregistrer les résultats des validations et détecter les anomalies
"""

import json
from datetime import datetime
from typing import Dict, Any

class ValidationLogger:
    def __init__(self, log_file: str = "price_validations.log", alert_threshold: float = 0.95):
        self.log_file = log_file
        self.alert_threshold = alert_threshold
        
    def log_validation(self, validation_data: Dict[str, Any]) -> None:
        """
        Enregistre une validation dans le log
        :param validation_data: {
            'article_id': str,
            'validation_time': str (ISO),
            'accuracy': float (0-1),
            'outdated_items': list,
            'corrected_values': dict
        }
        """
        timestamp = datetime.now().isoformat()
        entry = {
            **validation_data,
            'log_time': timestamp
        }
        
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(entry) + '\n')
        
        if validation_data.get('accuracy', 1) < self.alert_threshold:
            self._trigger_alert(entry)
    
    def _trigger_alert(self, log_entry: Dict[str, Any]) -> None:
        """Déclenche une alerte pour validation problématique"""
        alert_msg = f"""
        ⚠️ ALERTE DE VALIDATION - PRÉCISION TROP FAIBLE
        Article: {log_entry.get('article_id')}
        Précision: {log_entry.get('accuracy')*100:.2f}%
        Données obsolètes: {len(log_entry.get('outdated_items', []))}
        Dernière validation: {log_entry.get('validation_time')}
        """
        print(alert_msg)
        
        # Ici vous pourriez ajouter une notification email/slack/etc
        
    def get_validation_stats(self) -> Dict[str, Any]:
        """Retourne des statistiques sur les validations"""
        try:
            with open(self.log_file, 'r') as f:
                lines = f.readlines()
                
            if not lines:
                return {}
                
            validations = [json.loads(line) for line in lines]
            
            return {
                'total_validations': len(validations),
                'avg_accuracy': sum(v.get('accuracy', 0) for v in validations) / len(validations),
                'recent_accuracy': validations[-1].get('accuracy', 0),
                'alert_count': sum(1 for v in validations if v.get('accuracy', 1) < self.alert_threshold)
            }
        except FileNotFoundError:
            return {}
