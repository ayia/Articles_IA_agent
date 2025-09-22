"""
Outil CrewAI pour intégration des données Forex temps réel
Actualisation automatique toutes les 15 minutes
"""

from datetime import datetime, timedelta
import requests
from typing import Dict, Optional

class RealTimeForexAPITool:
    def __init__(self, refresh_interval: int = 15):
        """
        Initialise l'outil avec un intervalle de rafraîchissement
        :param refresh_interval: Intervalle en minutes (default: 15)
        """
        self.refresh_interval = refresh_interval
        self.last_update = None
        self.current_rates = {}
        self.API_SOURCES = {
            'OANDA': 'https://api-fxpractice.oanda.com/v3/accounts/...',
            'FXCM': 'https://api.fxcm.com/...',
            'Bloomberg': 'https://www.bloomberg.com/markets/api/...'
        }

    def _fetch_rate(self, pair: str) -> Optional[float]:
        """Récupère le taux actuel depuis 3 sources et retourne la moyenne"""
        rates = []
        for source, url in self.API_SOURCES.items():
            try:
                response = requests.get(url, params={'pair': pair}, timeout=5)
                if response.status_code == 200:
                    rates.append(float(response.json()['rate']))
            except Exception as e:
                print(f"⚠️ Error fetching from {source}: {str(e)}")
        
        return sum(rates)/len(rates) if rates else None

    def get_current_rate(self, pair: str) -> Dict:
        """
        Retourne le taux actuel avec vérification temporelle
        :return: {
            'rate': float,
            'timestamp': str (ISO format),
            'source': str,
            'is_fresh': bool
        }
        """
        now = datetime.utcnow()
        
        # Rafraîchir si nécessaire
        if not self.last_update or (now - self.last_update) > timedelta(minutes=self.refresh_interval):
            self.current_rates[pair] = {
                'rate': self._fetch_rate(pair),
                'timestamp': now.isoformat(),
                'source': 'multi-source average',
                'is_fresh': True
            }
            self.last_update = now
        
        return self.current_rates.get(pair, {
            'rate': None,
            'timestamp': now.isoformat(),
            'source': 'unavailable',
            'is_fresh': False
        })
