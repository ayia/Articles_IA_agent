"""
Outils de recherche web avec Serper API - FIABLE ET RAPIDE
Remplace DuckDuckGo par Serper pour éviter les erreurs de rate limiting
"""

import os
import requests
import json
import time
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Imports CrewAI pour l'héritage BaseTool
try:
    from crewai_tools import BaseTool
except ImportError:
    from crewai.tools.base_tool import BaseTool

class SerperWebSearchTool:
    """Outil de recherche web utilisant Serper API (Google Search)"""
    
    def __init__(self):
        self.api_key = os.getenv("SERPER_API_KEY")
        if not self.api_key:
            raise ValueError("❌ SERPER_API_KEY manquante dans .env")
        
        self.base_url = "https://google.serper.dev/search"
        print("✅ Serper API configurée")
    
    def search_web(self, query: str, num_results: int = 10, time_filter: str = "d") -> List[Dict[str, Any]]:
        """
        Recherche web avec Serper API
        
        Args:
            query: Requête de recherche
            num_results: Nombre de résultats (max 100)
            time_filter: Filtre temporel ('h'=heure, 'd'=jour, 'w'=semaine, 'm'=mois, 'y'=année)
        """
        try:
            headers = {
                'X-API-KEY': self.api_key,
                'Content-Type': 'application/json'
            }
            
            payload = {
                'q': query,
                'num': min(num_results, 100),  # Serper limite à 100
                'tbs': f'qdr:{time_filter}' if time_filter else None
            }
            
            # Supprimer les clés None
            payload = {k: v for k, v in payload.items() if v is not None}
            
            print(f"🔍 Recherche Serper: {query}")
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                # Traiter les résultats organiques
                for item in data.get('organic', []):
                    results.append({
                        'title': item.get('title', ''),
                        'snippet': item.get('snippet', ''),
                        'url': item.get('link', ''),
                        'source': 'serper_organic',
                        'position': item.get('position', 0)
                    })
                
                # Traiter les actualités si disponibles
                for item in data.get('news', []):
                    results.append({
                        'title': item.get('title', ''),
                        'snippet': item.get('snippet', ''),
                        'url': item.get('link', ''),
                        'source': 'serper_news',
                        'date': item.get('date', ''),
                        'imageUrl': item.get('imageUrl', '')
                    })
                
                print(f"✅ Trouvé {len(results)} résultats Serper")
                return results
                
            else:
                print(f"❌ Erreur Serper API: {response.status_code} - {response.text}")
                return []
                
        except Exception as e:
            print(f"❌ Erreur Serper: {str(e)}")
            return []
    
    def search_news(self, query: str, num_results: int = 10) -> List[Dict[str, Any]]:
        """Recherche spécialisée dans les actualités"""
        try:
            headers = {
                'X-API-KEY': self.api_key,
                'Content-Type': 'application/json'
            }
            
            payload = {
                'q': query,
                'num': min(num_results, 100),
                'tbm': 'nws'  # Mode actualités
            }
            
            print(f"📰 Recherche actualités Serper: {query}")
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                
                for item in data.get('news', []):
                    results.append({
                        'title': item.get('title', ''),
                        'snippet': item.get('snippet', ''),
                        'url': item.get('link', ''),
                        'source': item.get('source', ''),
                        'date': item.get('date', ''),
                        'imageUrl': item.get('imageUrl', ''),
                        'position': item.get('position', 0)
                    })
                
                print(f"✅ Trouvé {len(results)} actualités Serper")
                return results
                
            else:
                print(f"❌ Erreur Serper News: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"❌ Erreur Serper News: {str(e)}")
            return []
    
    def comprehensive_search(self, query: str, max_results: int = 20) -> Dict[str, Any]:
        """Recherche complète combinant web et actualités"""
        print(f"\n🔍 RECHERCHE SERPER COMPLÈTE pour: '{query}'")
        print("=" * 60)
        
        results = {
            'query': query,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'web_results': [],
            'news_results': [],
            'total_results': 0,
            'source': 'serper_api'
        }
        
        try:
            # 1. Recherche web générale
            print("🌐 Recherche web Serper...")
            web_results = self.search_web(query, num_results=max_results//2, time_filter='d')
            results['web_results'] = web_results
            
            # 2. Recherche actualités
            print("📰 Recherche actualités Serper...")
            news_results = self.search_news(query, num_results=max_results//2)
            results['news_results'] = news_results
            
            results['total_results'] = len(web_results) + len(news_results)
            
            print(f"✅ RECHERCHE TERMINÉE: {results['total_results']} résultats trouvés")
            print(f"   - Web: {len(web_results)} résultats")
            print(f"   - Actualités: {len(news_results)} résultats")
            
        except Exception as e:
            print(f"❌ Erreur dans la recherche: {e}")
            results['error'] = str(e)
        
        return results


class SerperSearchCrewAITool(BaseTool):
    """Intégration avec CrewAI - Outil Serper compatible BaseTool"""
    
    name: str = "serper_web_search"
    description: str = "Performs reliable web searches using Serper API (Google Search) with recent results filtering"
    
    def __init__(self, serper_api_key: str = None):
        super().__init__()
        # Si une clé API est fournie, on la définit dans les variables d'environnement
        if serper_api_key:
            os.environ['SERPER_API_KEY'] = serper_api_key
        
        # Initialiser le moteur de recherche avant de l'utiliser
        self._search_engine = None
        self._initialize_search_engine()
    
    def _initialize_search_engine(self):
        """Initialise le moteur de recherche de manière sécurisée"""
        try:
            self._search_engine = SerperWebSearchTool()
        except Exception as e:
            print(f"❌ Erreur lors de l'initialisation de SerperWebSearchTool: {str(e)}")
            self._search_engine = None
    
    @property
    def search_engine(self):
        """Propriété pour accéder au moteur de recherche avec vérification"""
        if self._search_engine is None:
            self._initialize_search_engine()
        return self._search_engine
    
    def _run(self, query: str) -> str:
        """
        Search the web for current information using Serper API
        
        Args:
            query: The search query string
            
        Returns:
            str: Formatted search results or error message
        """
        try:
            if not self.search_engine:
                error_msg = "❌ Le moteur de recherche Serper n'a pas pu être initialisé"
                print(error_msg)
                return error_msg
                
            print(f"🔍 Exécution de la recherche Serper: '{query}'")
            
            # Ajouter un filtre temporel pour les résultats récents
            current_date = datetime.now()
            recent_query = f"{query} after:{(current_date - timedelta(days=7)).strftime('%Y-%m-%d')}"
            
            print(f"🔍 Requête avec filtre temporel: '{recent_query}'")
            results = self.search_engine.comprehensive_search(recent_query, max_results=5)  # Réduit pour les tests
            
            if not results or (isinstance(results, dict) and results.get('total_results', 0) == 0):
                return "Aucun résultat trouvé pour cette requête."
                
            # Si results est un dictionnaire avec des clés web_results ou news_results, le formater
            if isinstance(results, dict) and ('web_results' in results or 'news_results' in results):
                return self._format_results(results)
            # Sinon, retourner les résultats bruts sous forme de chaîne
            return str(results)
            
        except Exception as e:
            error_msg = f"❌ Erreur lors de la recherche Serper: {str(e)}"
            print(error_msg)
            return error_msg
    
    def _format_results(self, results: Dict[str, Any]) -> str:
        """Formate les résultats de recherche pour l'affichage"""
        try:
            formatted = f"🔍 Résultats de recherche ({len(results.get('web_results', []))} web, {len(results.get('news_results', []))} actualités)\n"
            
            # Ajouter les résultats web
            if results.get('web_results'):
                formatted += "\n🌐 RÉSULTATS WEB:\n"
                for i, result in enumerate(results['web_results'][:3], 1):  # Limite à 3 résultats
                    formatted += f"{i}. {result.get('title', 'Sans titre')}\n"
                    formatted += f"   {result.get('snippet', 'Aucun extrait disponible')}\n"
                    if 'url' in result:
                        formatted += f"   🔗 {result['url']}\n"
                    formatted += "\n"
            
            # Ajouter les actualités
            if results.get('news_results'):
                formatted += "\n📰 DERNIÈRES ACTUALITÉS:\n"
                for i, news in enumerate(results['news_results'][:3], 1):  # Limite à 3 actualités
                    formatted += f"{i}. {news.get('title', 'Sans titre')}\n"
                    if 'date' in news:
                        formatted += f"   📅 {news['date']}\n"
                    formatted += f"   {news.get('snippet', 'Aucun extrait disponible')}\n"
                    if 'url' in news:
                        formatted += f"   🔗 {news['url']}\n"
                    formatted += "\n"
            
            return formatted
            
        except Exception as e:
            return f"❌ Erreur lors du formatage des résultats: {str(e)}"
        
    async def _arun(self, query: str) -> str:
        """Version asynchrone - utilise la version synchrone"""
        return self._run(query)


# Test rapide
if __name__ == "__main__":
    print("🧪 TEST DE L'OUTIL SERPER")
    print("=" * 50)
    
    try:
        # Créer l'instance
        search_tool = SerperWebSearchTool()
        
        # Test avec une requête
        test_query = "EUR USD exchange rate news today"
        results = search_tool.comprehensive_search(test_query, max_results=10)
        
        print(f"\n📊 RÉSULTATS DU TEST:")
        print(f"Total des résultats: {results['total_results']}")
        print(f"Résultats web: {len(results['web_results'])}")
        print(f"Actualités: {len(results['news_results'])}")
        
        if results['web_results']:
            print(f"\nPremier résultat web: {results['web_results'][0]['title']}")
        
        if results['news_results']:
            print(f"Première actualité: {results['news_results'][0]['title']}")
            
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
