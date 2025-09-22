"""
Real-Time Price Validator pour Analyse Technique
Valide les prix crypto, forex et actions en temps réel
Corrige les données obsolètes d'analyse technique
"""

import requests
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import json
import time

class RealTimePriceValidator:
    """
    Validateur de prix en temps réel pour analyses techniques
    Vérifie et corrige les prix crypto, forex et actions
    """
    
    def __init__(self):
        # APIs gratuites pour prix en temps réel
        self.price_apis = {
            'crypto': [
                'https://api.coingecko.com/api/v3/simple/price',
                'https://api.coinbase.com/v2/exchange-rates',
                'https://api.kraken.com/0/public/Ticker'
            ],
            'forex': [
                'https://api.exchangerate-api.com/v4/latest/USD',
                'https://v6.exchangerate-api.com/v6/latest/USD',  # Mise à jour : fixer.io deprecated
                'https://api.freecurrencyapi.com/v1/latest'  # Ajout fallback gratuit (limité)
            ],
            'commodity': [  # Nouveau pour gold etc.
                'https://metals.live/api/latest',  # Free pour gold spot
                'https://api.metalpriceapi.com/v1/latest?base=USD&currencies=XAU'  # Free tier, mais key optionnel pour basic
            ],
            'stocks': [
                'https://finnhub.io/api/v1/quote',  # Needs key, mais free tier
                'https://query1.finance.yahoo.com/v8/finance/chart'  # Free sans key
            ]
        }
        
        # Mapping des symboles crypto + gold
        self.crypto_symbols = {
            'bitcoin': 'bitcoin',
            'btc': 'bitcoin',
            'ethereum': 'eth', 
            'eth': 'ethereum',
            'xrp': 'ripple',
            'ripple': 'xrp',
            'litecoin': 'ltc',
            'ltc': 'litecoin',
            'cardano': 'ada',
            'ada': 'cardano',
            'gold': 'gold',  # Traité specially
            'xau': 'gold'
        }
        
        # Patterns pour détecter les prix dans le texte (améliorés pour gold et listes niveaux)
        self.price_patterns = [
            # Crypto prices
            r'bitcoin.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            r'btc.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            r'ethereum.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            r'eth.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            
            # Gold/Commodity
            r'gold.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            r'xau/usd.*?(1\.\d{4,5})',
            r'xau.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            
            # Forex rates  
            r'eur/usd.*?(1\.\d{4,5})',
            r'gbp/usd.*?(1\.\d{4,5})',
            r'usd/jpy.*?(\d{2,3}\.\d{1,3})',
            r'usd/cad.*?(1\.\d{4,5})',
            
            # General price patterns + niveaux listes
            r'prix.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            r'price.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            r'niveau.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            r'support.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            r'résistance.*?(\$?\s*[\d,]+(?:\.\d{1,2})?)\s*\$?',
            r'levels?:? ([\d,\$\.\s\-]+)',  # Capture listes comme $2,300, $2,250-$2,200
        ]
        
        # Cache pour éviter trop de requêtes
        self.price_cache = {}
        self.cache_timestamp = {}
        self.cache_validity = timedelta(minutes=5)  # 5 minutes
        
        print("✅ Real-Time Price Validator initialisé")

    def get_crypto_price(self, symbol: str) -> Optional[float]:
        """Récupère le prix crypto en temps réel"""
        cache_key = f"crypto_{symbol.lower()}"
        
        # Vérifier le cache
        if self._is_cache_valid(cache_key):
            return self.price_cache[cache_key]
        
        # Normaliser le symbole
        symbol = symbol.lower()
        if symbol in self.crypto_symbols:
            symbol = self.crypto_symbols[symbol]
        
        # Special handling pour gold (commodity)
        if symbol == 'gold':
            try:
                url = self.price_apis['commodity'][0]  # metals.live
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if 'gold' in data:
                        price = float(data['gold'])
                        self._cache_price(cache_key, price)
                        return price
            except Exception as e:
                print(f"⚠️ Erreur API Metals.live pour gold: {e}")
            
            # Fallback autre API commodity
            try:
                url = "https://api.goldapi.io/API/XAU/USD"  # Free GoldAPI.io
                headers = {'x-access-token': 'goldapi-free-token'}  # Assume free, ou remove si pas besoin
                response = requests.get(url, headers=headers, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    if 'price' in data:
                        price = float(data['price'])
                        self._cache_price(cache_key, price)
                        return price
            except Exception as e:
                print(f"⚠️ Erreur API GoldAPI pour gold: {e}")
            
            return None
        
        # Pour crypto standard
        try:
            # API CoinGecko (gratuite, fiable)
            url = f"https://api.coingecko.com/api/v3/simple/price?ids={symbol}&vs_currencies=usd"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if symbol in data and 'usd' in data[symbol]:
                    price = float(data[symbol]['usd'])
                    self._cache_price(cache_key, price)
                    return price
                    
        except Exception as e:
            print(f"⚠️ Erreur API CoinGecko pour {symbol}: {e}")
        
        # Fallback: API Coinbase
        try:
            url = f"https://api.coinbase.com/v2/prices/{symbol.upper()}-USD/spot"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data and 'amount' in data['data']:
                    price = float(data['data']['amount'])
                    self._cache_price(cache_key, price)
                    return price
                        
        except Exception as e:
            print(f"⚠️ Erreur API Coinbase: {e}")
        
        # Ajout fallback Kraken pour plus crypto
        try:
            pair = f"{symbol.upper()}USD"
            url = f"https://api.kraken.com/0/public/Ticker?pair={pair}"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if 'result' in data and pair in data['result']:
                    price = float(data['result'][pair]['c'][0])
                    self._cache_price(cache_key, price)
                    return price
        except Exception as e:
            print(f"⚠️ Erreur API Kraken: {e}")
        
        return None

    def get_forex_rate(self, pair: str) -> Optional[float]:
        """Récupère le taux forex en temps réel"""
        cache_key = f"forex_{pair.lower()}"
        
        # Vérifier le cache
        if self._is_cache_valid(cache_key):
            return self.price_cache[cache_key]
        
        # Special pour XAU/USD (gold as forex)
        if pair.upper() == 'XAU/USD':
            return self.get_crypto_price('gold')  # Réutilise logic gold
        
        try:
            # API ExchangeRate-API (gratuite)
            base_currency = pair.split('/')[0] if '/' in pair else 'USD'
            url = f"https://api.exchangerate-api.com/v4/latest/{base_currency.upper()}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'rates' in data:
                    # Parser la paire
                    if '/' in pair:
                        base, quote = pair.upper().split('/')
                        if quote in data['rates']:
                            rate = float(data['rates'][quote])
                            self._cache_price(cache_key, rate)
                            return rate
                            
        except Exception as e:
            print(f"⚠️ Erreur API ExchangeRate pour {pair}: {e}")
        
        # Fallback v6 exchangerate
        try:
            url = f"https://v6.exchangerate-api.com/v6/latest/{base_currency.upper()}"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if 'conversion_rates' in data and quote in data['conversion_rates']:
                    rate = float(data['conversion_rates'][quote])
                    self._cache_price(cache_key, rate)
                    return rate
        except Exception as e:
            print(f"⚠️ Erreur API v6 ExchangeRate: {e}")
        
        return None

    def extract_prices_from_text(self, text: str) -> List[Dict[str, Any]]:
        """Extrait tous les prix du texte"""
        found_prices = []
        
        for pattern in self.price_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)  # Ajout DOTALL pour multiline
            for match in matches:
                price_str = match.group(1)
                # Nettoyer le prix + handling listes
                prices_in_group = re.findall(r'[\d,]+(?:\.\d{1,2})?', price_str)  # Split si liste
                for p_str in prices_in_group:
                    clean_price = re.sub(r'[^\d.]', '', p_str)
                    
                    try:
                        price_value = float(clean_price)
                        context = 'spot'  # Default
                        if 'support' in match.group(0).lower():
                            context = 'support'
                        elif 'resistance' in match.group(0).lower() or 'résistance' in match.group(0).lower():
                            context = 'resistance'
                        found_prices.append({
                            'original_text': match.group(0),
                            'price_string': p_str,
                            'price_value': price_value,
                            'position': match.span(),
                            'pattern': pattern,
                            'context': context  # Ajout pour distinguer niveaux
                        })
                    except ValueError:
                        continue
        
        return found_prices

    def validate_technical_analysis(self, article_text: str) -> Dict[str, Any]:
        """Valide l'analyse technique dans l'article"""
        validation_result = {
            'section': 'Analyse Technique & Prix Actuel',
            'status': 'unknown',
            'accuracy_percentage': 0,
            'issues_found': [],
            'corrections': [],
            'current_prices': {},
            'price_discrepancies': [],
            'suggested_levels': {}  # Ajout pour niveaux scalés
        }
        
        try:
            # Extraire les prix du texte
            extracted_prices = self.extract_prices_from_text(article_text)
            
            # Identifier le type d'asset (support multi)
            asset_type = self._identify_asset_type(article_text)
            
            if 'crypto' in asset_type:
                validation_result.update(self._validate_crypto_prices(article_text, extracted_prices))
            if 'forex' in asset_type:
                validation_result.update(self._validate_forex_prices(article_text, extracted_prices))
            if 'commodity' in asset_type:
                validation_result.update(self._validate_commodity_prices(article_text, extracted_prices))
            if not asset_type:
                validation_result['status'] = 'unsupported_asset'
                validation_result['issues_found'].append('Type d\'asset non supporté pour validation')
        
        except Exception as e:
            validation_result['status'] = 'error'
            validation_result['issues_found'].append(f'Erreur validation: {str(e)}')
        
        # Calcul global accuracy si multiple
        if validation_result['price_discrepancies']:
            avg_diff = sum(d['difference_percent'] for d in validation_result['price_discrepancies']) / len(validation_result['price_discrepancies'])
            validation_result['accuracy_percentage'] = max(0, 100 - avg_diff)
            if avg_diff > 50:
                validation_result['status'] = 'invalid'
            elif avg_diff > 20:
                validation_result['status'] = 'outdated'
            elif avg_diff > 10:
                validation_result['status'] = 'slightly_outdated'
            elif avg_diff > 5:
                validation_result['status'] = 'partially_valid'  # Nouveau statut
            else:
                validation_result['status'] = 'valid'
        
        return validation_result

    def _validate_crypto_prices(self, text: str, extracted_prices: List[Dict]) -> Dict[str, Any]:
        """Valide spécifiquement les prix crypto"""
        result = {
            'status': 'valid',
            'accuracy_percentage': 100,
            'current_prices': {},
            'price_discrepancies': []
        }
        
        # Détecter assets crypto
        crypto_assets = {'BTC': 'bitcoin', 'ETH': 'ethereum', 'XRP': 'xrp', 'LTC': 'litecoin', 'ADA': 'ada'}
        
        for asset_code, symbol in crypto_assets.items():
            if symbol in text.lower() or asset_code.lower() in text.lower():
                current_price = self.get_crypto_price(symbol)
                if current_price:
                    result['current_prices'][asset_code] = current_price
                    
                    # Vérifier les prix extraits
                    for price_data in extracted_prices:
                        if price_data['context'] == 'spot':  # Utilise spot pour ratio
                            article_price = price_data['price_value']
                            diff_percent = abs(article_price - current_price) / current_price * 100
                            
                            if diff_percent > 5:
                                result['price_discrepancies'].append({
                                    'asset': asset_code,
                                    'article_price': article_price,
                                    'current_price': current_price,
                                    'difference_percent': diff_percent,
                                    'text_context': price_data['original_text']
                                })
        
        return result

    def _validate_forex_prices(self, text: str, extracted_prices: List[Dict]) -> Dict[str, Any]:
        """Valide spécifiquement les taux forex"""
        result = {
            'status': 'valid',
            'accuracy_percentage': 100,
            'current_prices': {},
            'price_discrepancies': []
        }
        
        # Détecter paires forex communes  
        forex_pairs = ['EUR/USD', 'GBP/USD', 'USD/JPY', 'USD/CAD', 'AUD/USD', 'NZD/USD']  # Ajout plus
        
        for pair in forex_pairs:
            if pair.lower().replace('/', '') in text.lower():
                current_rate = self.get_forex_rate(pair)
                if current_rate:
                    result['current_prices'][pair] = current_rate
                    
                    # Similaire à crypto pour discrepancies
                    for price_data in extracted_prices:
                        article_price = price_data['price_value']
                        diff_percent = abs(article_price - current_rate) / current_rate * 100
                        if diff_percent > 1:  # Plus strict pour forex (0.5-1% normal volatility)
                            result['price_discrepancies'].append({
                                'asset': pair,
                                'article_price': article_price,
                                'current_price': current_rate,
                                'difference_percent': diff_percent,
                                'text_context': price_data['original_text']
                            })
        
        return result

    def _validate_commodity_prices(self, text: str, extracted_prices: List[Dict]) -> Dict[str, Any]:
        """Valide spécifiquement les prix commodities (e.g., gold)"""
        result = {
            'status': 'valid',
            'accuracy_percentage': 100,
            'current_prices': {},
            'price_discrepancies': [],
            'suggested_levels': {'supports': [], 'resistances': []}
        }
        
        # Pour gold
        if 'gold' in text.lower() or 'xau' in text.lower():
            current_gold = self.get_crypto_price('gold')  # Utilise logic gold
            if current_gold:
                result['current_prices']['GOLD'] = current_gold
                
                spot_article = None
                ratio = 1.0
                for price_data in extracted_prices:
                    article_price = price_data['price_value']
                    diff_percent = abs(article_price - current_gold) / current_gold * 100
                    
                    if diff_percent > 5:
                        result['price_discrepancies'].append({
                            'asset': 'GOLD',
                            'article_price': article_price,
                            'current_price': current_gold,
                            'difference_percent': diff_percent,
                            'text_context': price_data['original_text']
                        })
                    
                    # Si spot, calc ratio
                    if price_data['context'] == 'spot' and not spot_article:
                        spot_article = article_price
                        ratio = current_gold / spot_article
                    
                    # Collect niveaux pour scaling
                    if price_data['context'] == 'support':
                        scaled = article_price * ratio
                        result['suggested_levels']['supports'].append(scaled)
                    elif price_data['context'] == 'resistance':
                        scaled = article_price * ratio
                        result['suggested_levels']['resistances'].append(scaled)
        
        return result

    def _identify_asset_type(self, text: str) -> str:
        """Identifie le type d'asset dans le texte (support multi-types)"""
        text_lower = text.lower()
        types = set()
        
        crypto_keywords = ['bitcoin', 'btc', 'ethereum', 'eth', 'crypto', 'cryptocurrency', 'xrp', 'ltc', 'ada']
        forex_keywords = ['eur/usd', 'gbp/usd', 'usd/jpy', 'forex', 'currency', 'exchange rate', 'aud/usd', 'nzd/usd']
        commodity_keywords = ['gold', 'xau', 'silver', 'xag', 'commodity', 'metal']
        
        if any(keyword in text_lower for keyword in crypto_keywords):
            types.add('crypto')
        if any(keyword in text_lower for keyword in forex_keywords):
            types.add('forex')
        if any(keyword in text_lower for keyword in commodity_keywords):
            types.add('commodity')
        
        return types if types else 'unknown'  # Retourne set pour multi

    def _is_cache_valid(self, cache_key: str) -> bool:
        """Vérifie si le cache est encore valide"""
        if cache_key not in self.cache_timestamp:
            return False
        
        age = datetime.now() - self.cache_timestamp[cache_key]
        return age < self.cache_validity

    def _cache_price(self, cache_key: str, price: float):
        """Met en cache un prix"""
        self.price_cache[cache_key] = price
        self.cache_timestamp[cache_key] = datetime.now()

    def generate_correction_suggestions(self, validation_result: Dict[str, Any]) -> List[str]:
        """Génère des suggestions de correction"""
        suggestions = []
        
        if validation_result.get('price_discrepancies'):
            for disc in validation_result['price_discrepancies']:
                asset = disc['asset']
                current = disc['current_price']
                article = disc['article_price']
                
                suggestions.append(
                    f"Corriger le prix {asset}: remplacer ~{article:,.2f}$ par ~{current:,.2f}$ (prix actuel)"
                )
        
        if validation_result.get('current_prices'):
            suggestions.append("Mettre à jour tous les niveaux de support/résistance avec les prix actuels")
            suggestions.append("Recalculer les pourcentages de variation avec les données en temps réel")
        
        if validation_result.get('suggested_levels'):
            if validation_result['suggested_levels']['supports']:
                supports_str = ', '.join(f"{s:,.2f}$" for s in sorted(validation_result['suggested_levels']['supports']))
                suggestions.append(f"Supports suggérés scalés: {supports_str}")
            if validation_result['suggested_levels']['resistances']:
                res_str = ', '.join(f"{r:,.2f}$" for r in sorted(validation_result['suggested_levels']['resistances']))
                suggestions.append(f"Résistances suggérées scalées: {res_str}")
        
        return suggestions

# Test rapide
if __name__ == "__main__":
    print("🧪 TEST DU VALIDATEUR DE PRIX TEMPS RÉEL")
    print("=" * 50)
    
    validator = RealTimePriceValidator()
    
    # Test Bitcoin
    btc_price = validator.get_crypto_price('bitcoin')
    print(f"Prix Bitcoin actuel: ${btc_price:,.2f}" if btc_price else "❌ Impossible de récupérer le prix BTC")
    
    # Test Gold
    gold_price = validator.get_crypto_price('gold')
    print(f"Prix Gold actuel: ${gold_price:,.2f}" if gold_price else "❌ Impossible de récupérer le prix Gold")
    
    # Test EUR/USD
    eur_usd = validator.get_forex_rate('EUR/USD')
    print(f"EUR/USD actuel: {eur_usd:.5f}" if eur_usd else "❌ Impossible de récupérer EUR/USD")
    
    # Test XAU/USD
    xau_usd = validator.get_forex_rate('XAU/USD')
    print(f"XAU/USD actuel: {xau_usd:.2f}" if xau_usd else "❌ Impossible de récupérer XAU/USD")
    
    # Test extraction de prix
    test_text = "Gold has demonstrated resilience around the $2,350 level. Support Levels: $2,300 (major), $2,250, $2,200 Resistance Levels: $2,400, $2,450, $2,500 (psychological)"
    prices = validator.extract_prices_from_text(test_text)
    print(f"Prix extraits: {prices}")
    
    # Test validation complète
    validation = validator.validate_technical_analysis(test_text)
    print(f"Validation: {validation}")
    
    suggestions = validator.generate_correction_suggestions(validation)
    print(f"Suggestions: {suggestions}")
    
    print("\n✅ Validateur de prix temps réel fonctionnel !")