"""
RSS Headline Generator
Génère automatiquement des headlines à partir des flux RSS récents (dernière heure)
"""

import feedparser
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import random
import time
from dateutil import parser
import re

class RSSHeadlineGenerator:
    """
    Générateur automatique de headlines depuis les flux RSS
    Récupère les news des dernières heures et sélectionne les meilleures
    """
    
    def __init__(self):
        # Sources RSS spécialisées par catégorie trading
        self.rss_feeds = {
            'forex': [
                'https://www.forexlive.com/feed/',
                'https://feeds.reuters.com/reuters/UKPersonalFinanceNews',
                'https://rss.cnn.com/rss/money_markets.rss',
                'https://feeds.marketwatch.com/marketwatch/marketpulse/',
                'https://feeds.bbci.co.uk/news/business/rss.xml'
            ],
            'crypto': [
                'https://cointelegraph.com/rss',
                'https://coindesk.com/arc/outboundfeeds/rss/',
                'https://decrypt.co/feed',
                'https://feeds.feedburner.com/bitcoinmagazine/RFSY'
            ],
            'stocks': [
                'https://feeds.reuters.com/reuters/businessNews',
                'https://www.marketwatch.com/rss/topstories',
                'https://rss.cnn.com/rss/money_markets.rss',
                'https://feeds.bbci.co.uk/news/business/rss.xml'
            ],
            'commodities': [
                'https://oilprice.com/rss/main',
                'https://www.kitco.com/rss/KitcoNews.xml',
                'https://feeds.reuters.com/reuters/UKPersonalFinanceNews'
            ],
            'economic': [
                'https://feeds.reuters.com/reuters/businessNews',
                'https://rss.cnn.com/rss/money_topstories.rss',
                'https://feeds.bbci.co.uk/news/business/rss.xml'
            ]
        }
        
        # Mots-clés pour scoring des headlines par catégorie
        self.category_keywords = {
            'forex': ['USD', 'EUR', 'GBP', 'JPY', 'forex', 'currency', 'exchange rate', 'Fed', 'ECB', 'BoE', 'central bank'],
            'crypto': ['bitcoin', 'ethereum', 'crypto', 'blockchain', 'BTC', 'ETH', 'cryptocurrency', 'digital asset'],
            'stocks': ['stock', 'shares', 'equity', 'market', 'S&P', 'Dow', 'NASDAQ', 'earnings', 'IPO'],
            'commodities': ['oil', 'gold', 'silver', 'copper', 'commodity', 'crude', 'precious metals', 'energy'],
            'economic': ['GDP', 'inflation', 'employment', 'CPI', 'unemployment', 'economic', 'economy', 'recession']
        }
        
        # Headers pour éviter les blocages
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        print("✅ RSS Headline Generator initialisé")

    def is_recent_article(self, published_date: str, hours_threshold: int = 1) -> bool:
        """
        Vérifie si un article est récent (dans les X heures)
        """
        try:
            if not published_date:
                return False
            
            from dateutil import tz
                
            # Parser la date de publication
            pub_date = parser.parse(published_date)
            
            # Rendre timezone-aware si nécessaire
            if pub_date.tzinfo is None:
                pub_date = pub_date.replace(tzinfo=tz.tzutc())
            
            # Date actuelle
            now = datetime.now(tz.tzutc())
            
            # Calculer la différence
            time_diff = now - pub_date
            hours_ago = time_diff.total_seconds() / 3600
            
            return hours_ago <= hours_threshold
            
        except Exception as e:
            print(f"⚠️ Erreur parsing date {published_date}: {e}")
            return False

    def calculate_headline_score(self, title: str, summary: str, category: str) -> float:
        """
        Calculate un score pour un headline basé sur la pertinence et l'impact
        """
        score = 0.0
        text = f"{title} {summary}".lower()
        
        # Points pour les mots-clés de catégorie
        category_words = self.category_keywords.get(category, [])
        for keyword in category_words:
            if keyword.lower() in text:
                score += 10
        
        # Points pour les mots d'impact
        impact_words = ['breaks', 'surges', 'crashes', 'hits', 'reaches', 'jumps', 'falls', 'soars', 'rally', 'drops']
        for word in impact_words:
            if word in text:
                score += 8
        
        # Points pour les chiffres/pourcentages
        if re.search(r'\d+%', title):
            score += 15
        if re.search(r'\$\d+', title):
            score += 10
        
        # Bonus pour les titres courts et percutants
        if len(title) <= 80:
            score += 5
        
        # Malus pour les titres trop longs
        if len(title) > 120:
            score -= 5
            
        return score

    def get_latest_headlines(self, category: str = None, hours_back: int = 1, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Récupère les headlines récents d'une catégorie ou toutes
        """
        headlines = []
        
        # Déterminer les catégories à traiter
        categories_to_process = [category] if category else list(self.rss_feeds.keys())
        
        print(f"🔍 Recherche de headlines récents ({hours_back}h) pour: {', '.join(categories_to_process)}")
        
        for cat in categories_to_process:
            if cat not in self.rss_feeds:
                continue
                
            print(f"📡 Scanning {cat} RSS feeds...")
            
            for feed_url in self.rss_feeds[cat]:
                try:
                    # Délai pour éviter la surcharge
                    time.sleep(random.uniform(0.5, 1.0))
                    
                    # Parser le feed RSS
                    feed = feedparser.parse(feed_url)
                    
                    for entry in feed.entries[:20]:  # Max 20 par feed
                        title = entry.get('title', '').strip()
                        summary = entry.get('summary', '').strip()
                        link = entry.get('link', '')
                        published = entry.get('published', '')
                        
                        # Vérifier si récent
                        if not self.is_recent_article(published, hours_back):
                            continue
                            
                        # Calculer le score
                        score = self.calculate_headline_score(title, summary, cat)
                        
                        headlines.append({
                            'title': title,
                            'summary': summary,
                            'link': link,
                            'published': published,
                            'category': cat,
                            'source': feed_url,
                            'score': score
                        })
                        
                except Exception as e:
                    print(f"⚠️ Erreur avec {feed_url}: {str(e)[:50]}...")
                    continue
        
        # Trier par score décroissant et limiter
        headlines.sort(key=lambda x: x['score'], reverse=True)
        top_headlines = headlines[:limit]
        
        print(f"✅ {len(top_headlines)} headlines récents trouvés")
        
        return top_headlines

    def get_best_headline(self, category: str = None, hours_back: int = 1) -> Optional[Dict[str, Any]]:
        """
        Récupère le meilleur headline récent
        """
        headlines = self.get_latest_headlines(category, hours_back, limit=1)
        
        if headlines:
            best = headlines[0]
            print(f"🏆 Meilleur headline trouvé: {best['title'][:60]}... (score: {best['score']:.1f})")
            return best
        else:
            print("❌ Aucun headline récent trouvé")
            return None

    def generate_fallback_headline(self, category: str = None) -> str:
        """
        Génère un headline de fallback si aucun RSS disponible
        """
        current_time = datetime.now().strftime('%H:%M UTC')
        
        if category:
            return f"Live {category.title()} Market Analysis - {current_time}"
        else:
            return f"Live Financial Markets Update - {current_time}"

    def get_automatic_headline(self, category: str = None, hours_back: int = 1) -> str:
        """
        Génère automatiquement un headline pour l'API
        Retourne soit un headline récent RSS, soit un fallback
        """
        print(f"🚀 Génération automatique de headline pour {category or 'toutes catégories'}")
        
        # Essayer de récupérer un headline récent
        best_headline = self.get_best_headline(category, hours_back)
        
        if best_headline:
            return best_headline['title']
        else:
            # Fallback
            fallback = self.generate_fallback_headline(category)
            print(f"🔄 Utilisation du fallback: {fallback}")
            return fallback

# Test rapide
if __name__ == "__main__":
    generator = RSSHeadlineGenerator()
    
    # Test pour chaque catégorie
    for category in ['forex', 'crypto', 'stocks']:
        print(f"\n--- Test {category.upper()} ---")
        headline = generator.get_automatic_headline(category, hours_back=2)
        print(f"Generated: {headline}")
