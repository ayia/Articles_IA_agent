"""
Advanced Economic Data Validator for financial news articles.
Validates economic and financial data points within a given text against live APIs.
"""

import re
import requests
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import os
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

class EconomicDataValidator:
    """
    Validates economic and financial data points within a given text against live APIs.
    """
    
    def __init__(self):
        """Initializes the validator with API sources and cache settings."""
        self.data_sources = {
            "forex": "https://api.exchangerate-api.com/v4/latest/USD",
            "fred": "https://api.stlouisfed.org/fred/series/observations",
            "dxy": "https://api.alternative.me/v2/ticker/dollar-index/",
            "fed_calendar": "https://www.federalreserve.gov/json/calendar.json"
        }
        self.fred_api_key = os.getenv("FRED_API_KEY", "")
        self.cached_data = {}
        self.cache_timestamp = {}
        self.cache_validity = {
            "forex": timedelta(hours=4),
            "inflation": timedelta(days=20),
            "unemployment": timedelta(days=20),
            "treasury": timedelta(days=1),
            "dxy": timedelta(hours=4),
            "fed_calendar": timedelta(days=7),
            "fed_rates": timedelta(days=1),
        }
        
        # Vérifier la configuration des API keys
        if self.fred_api_key:
            print("✅ Economic Data Validator initialized with FRED API")
        else:
            print("⚠️ Economic Data Validator initialized - FRED API key missing")
            print("💡 Add FRED_API_KEY to .env file for full economic data validation")

    def validate_article_data(self, article_content: str) -> Dict[str, Any]:
        """Validates all supported economic data points in the article content."""
        print("🔍 Validating article economic data...")
        results = {
            "forex_rates": self._validate_forex_rates(article_content),
            "inflation_data": self._validate_inflation_data(article_content),
            "unemployment_data": self._validate_unemployment_data(article_content),
            "treasury_yields": self._validate_treasury_yields(article_content),
            "fed_rates": self._validate_fed_rates(article_content),
            "dxy_index": self._validate_dxy_index(article_content),
            "validation_timestamp": datetime.now().isoformat(),
            "overall_accuracy": 0.0
        }
        
        total_metrics, accurate_metrics = 0, 0
        for category, cat_results in results.items():
            if isinstance(cat_results, dict) and cat_results.get("metrics_found", 0) > 0:
                total_metrics += cat_results["metrics_found"]
                accurate_metrics += cat_results["metrics_accurate"]
        
        if total_metrics > 0:
            results["overall_accuracy"] = round(accurate_metrics / total_metrics * 100, 1)
        
        print(f"✅ Validation complete. Overall Accuracy: {results['overall_accuracy']}%")
        return results

    def _validate_forex_rates(self, article_content: str) -> Dict[str, Any]:
        """Validates forex rates mentioned in the article."""
        print("🔍 Validating forex rates...")
        results = {'metrics_found': 0, 'metrics_accurate': 0, 'details': []}
        current_rates = self._get_current_forex_rates()
        if not current_rates:
            return results

        patterns = {
            "EUR/USD": r"EUR/USD(?:[\s\S]{0,15})(\d+\.\d{2,4})",
            "GBP/USD": r"GBP/USD(?:[\s\S]{0,15})(\d+\.\d{2,4})",
            "USD/JPY": r"USD/JPY(?:[\s\S]{0,15})(\d{2,3}\.\d{1,3})",
        }

        for pair, pattern in patterns.items():
            matches = re.findall(pattern, article_content, re.IGNORECASE)
            for match in matches:
                try:
                    article_rate = float(match)
                    current_rate = current_rates.get(pair)
                    if current_rate:
                        diff_pct = abs((article_rate - current_rate) / current_rate * 100)
                        is_accurate = diff_pct < 2.0  # 2% tolerance
                        results['metrics_found'] += 1
                        if is_accurate:
                            results['metrics_accurate'] += 1
                        results['details'].append({
                            'pair': pair,
                            'article_value': article_rate,
                            'current_value': round(current_rate, 4),
                            'difference_pct': round(diff_pct, 2),
                            'is_accurate': is_accurate
                        })
                except (ValueError, TypeError):
                    continue
        return results

    def _validate_inflation_data(self, article_content: str) -> Dict[str, Any]:
        """Validates inflation data (CPI) mentioned in the article."""
        print("🔍 Validating inflation data...")
        results = {'metrics_found': 0, 'metrics_accurate': 0, 'details': []}
        current_inflation = self._get_current_inflation_data()
        if not current_inflation:
            return results

        patterns = {
            "CPI_headline": r"(?:headline inflation|inflation rate|CPI)[^\d\r\n]*?(\d+\.\d+)\%?",
            "CPI_core": r"core inflation[^\d\r\n]*?(\d+\.\d+)\%?"
        }

        for metric, pattern in patterns.items():
            matches = re.findall(pattern, article_content, re.IGNORECASE)
            for match in matches:
                try:
                    article_value = float(match)
                    current_value = current_inflation.get(metric)
                    if current_value:
                        diff = abs(article_value - current_value)
                        is_accurate = diff <= 0.2  # 0.2 percentage point tolerance
                        results['metrics_found'] += 1
                        if is_accurate:
                            results['metrics_accurate'] += 1
                        results['details'].append({
                            'metric': metric,
                            'article_value': article_value,
                            'current_value': current_value,
                            'difference_pp': round(diff, 2),
                            'is_accurate': is_accurate
                        })
                except (ValueError, TypeError):
                    continue
        return results

    def _validate_unemployment_data(self, article_content: str) -> Dict[str, Any]:
        """Validates unemployment data mentioned in the article."""
        print("🔍 Validating unemployment data...")
        results = {'metrics_found': 0, 'metrics_accurate': 0, 'details': []}
        current_unemployment = self._get_current_unemployment_data()
        if not current_unemployment:
            return results

        patterns = {
            "unemployment_rate": r"unemployment rate[^\d\r\n]*?(\d+\.\d+)\%?",
            "initial_claims": r"initial claims[^\d\r\n]*?(\d{3}\,?\d{3})"
        }

        for metric, pattern in patterns.items():
            matches = re.findall(pattern, article_content, re.IGNORECASE)
            for match in matches:
                try:
                    article_value = float(match.replace(',', ''))
                    current_value = current_unemployment.get(metric)
                    if current_value:
                        is_accurate = False
                        if metric == "unemployment_rate":
                            diff = abs(article_value - current_value)
                            is_accurate = diff <= 0.2  # 0.2 pp tolerance
                        elif metric == "initial_claims":
                            diff = abs((article_value - current_value) / current_value * 100)
                            is_accurate = diff <= 5.0  # 5% tolerance

                        results['metrics_found'] += 1
                        if is_accurate:
                            results['metrics_accurate'] += 1
                        results['details'].append({
                            'metric': metric,
                            'article_value': article_value,
                            'current_value': current_value,
                            'difference': round(diff, 2),
                            'is_accurate': is_accurate
                        })
                except (ValueError, TypeError):
                    continue
        return results

    def _validate_treasury_yields(self, article_content: str) -> Dict[str, Any]:
        """Validates Treasury yields mentioned in the article."""
        print("🔍 Validating Treasury yields...")
        results = {'metrics_found': 0, 'metrics_accurate': 0, 'details': []}
        current_yields = self._get_current_treasury_yields()
        if not current_yields:
            return results

        patterns = {
            "2Y": r"(?:2|two)[-\s]year treasury yield[^\d\r\n]*?(\d+\.\d+)\%?",
            "10Y": r"(?:10|ten)[-\s]year treasury yield[^\d\r\n]*?(\d+\.\d+)\%?",
            "30Y": r"(?:30|thirty)[-\s]year treasury yield[^\d\r\n]*?(\d+\.\d+)\%?"
        }

        for tenor, pattern in patterns.items():
            matches = re.findall(pattern, article_content, re.IGNORECASE)
            for match in matches:
                try:
                    article_value = float(match)
                    current_value = current_yields.get(tenor)
                    if current_value:
                        diff = abs(article_value - current_value)
                        is_accurate = diff <= 0.2  # 0.2 percentage point tolerance
                        results['metrics_found'] += 1
                        if is_accurate:
                            results['metrics_accurate'] += 1
                        results['details'].append({
                            'tenor': tenor,
                            'article_value': article_value,
                            'current_value': current_value,
                            'difference_pp': round(diff, 2),
                            'is_accurate': is_accurate
                        })
                except (ValueError, TypeError):
                    continue
        return results

    def _validate_fed_rates(self, article_content: str) -> Dict[str, Any]:
        """Validates the effective Fed rate mentioned in the article."""
        print("🔍 Validating Fed rates...")
        results = {'metrics_found': 0, 'metrics_accurate': 0, 'details': []}
        current_rates = self._get_current_fed_rates()
        if not current_rates or 'effective_rate' not in current_rates:
            return results

        pattern = r"(?:Fed funds rate|effective federal funds rate)[^\d\r\n]*?(\d+\.\d+)\%?"
        matches = re.findall(pattern, article_content, re.IGNORECASE)
        
        for match in matches:
            try:
                article_rate = float(match)
                current_rate = current_rates['effective_rate']
                diff = abs(article_rate - current_rate)
                is_accurate = diff <= 0.1  # 0.1 pp tolerance
                results['metrics_found'] += 1
                if is_accurate:
                    results['metrics_accurate'] += 1
                results['details'].append({
                    'metric': 'effective_rate',
                    'article_value': article_rate,
                    'current_value': current_rate,
                    'difference_pp': round(diff, 2),
                    'is_accurate': is_accurate
                })
            except (ValueError, TypeError):
                continue
        return results

    def _validate_dxy_index(self, article_content: str) -> Dict[str, Any]:
        """Validates the DXY index value mentioned in the article."""
        print("🔍 Validating DXY index...")
        results = {'metrics_found': 0, 'metrics_accurate': 0, 'details': []}
        current_dxy = self._get_current_dxy_index()
        if not current_dxy or 'current' not in current_dxy:
            return results

        pattern = r"(?:DXY|dollar index)[^\d\r\n]*?(\d{2,3}\.\d+)"
        matches = re.findall(pattern, article_content, re.IGNORECASE)

        for match in matches:
            try:
                article_value = float(match)
                current_value = current_dxy['current']
                diff_pct = abs((article_value - current_value) / current_value * 100)
                is_accurate = diff_pct <= 2.0  # 2% tolerance
                results['metrics_found'] += 1
                if is_accurate:
                    results['metrics_accurate'] += 1
                results['details'].append({
                    'metric': 'DXY',
                    'article_value': article_value,
                    'current_value': current_value,
                    'difference_pct': round(diff_pct, 2),
                    'is_accurate': is_accurate
                })
            except (ValueError, TypeError):
                continue
        return results

    # --- Live Data Fetching Methods ---
    def _fetch_from_fred(self, series_ids: Dict[str, str], cache_key: str) -> Dict[str, float]:
        """Fetches data from FRED API with caching."""
        if (cache_key in self.cached_data and 
            datetime.now() - self.cache_timestamp.get(cache_key, datetime.min) < self.cache_validity[cache_key]):
            return self.cached_data[cache_key]
        
        if not self.fred_api_key:
            print(f"⚠️ FRED API key not set. Cannot fetch {cache_key}.")
            return {}
        
        try:
            data = {}
            for key, series_id in series_ids.items():
                params = {
                    'series_id': series_id,
                    'api_key': self.fred_api_key,
                    'file_type': 'json',
                    'sort_order': 'desc',
                    'limit': 1
                }
                response = requests.get(self.data_sources["fred"], params=params, timeout=10)
                if response.status_code == 200 and response.json().get('observations'):
                    obs = response.json()['observations']
                    if obs and obs[0]['value'] != '.':
                        data[key] = float(obs[0]['value'])
            
            if data:
                self.cached_data[cache_key] = data
                self.cache_timestamp[cache_key] = datetime.now()
                print(f"✅ Fetched live {cache_key} data from FRED.")
                return data
        except Exception as e:
            print(f"⚠️ Could not fetch {cache_key} data from FRED: {e}")
        return {}

    def _get_current_inflation_data(self) -> Dict[str, float]:
        """Gets current inflation data from FRED."""
        return self._fetch_from_fred({
            "CPI_headline": "CPIAUCSL",
            "CPI_core": "CPILFESL"
        }, "inflation")

    def _get_current_unemployment_data(self) -> Dict[str, float]:
        """Gets current unemployment data from FRED."""
        return self._fetch_from_fred({
            "unemployment_rate": "UNRATE",
            "initial_claims": "ICSA"
        }, "unemployment")

    def _get_current_treasury_yields(self) -> Dict[str, float]:
        """Gets current Treasury yields from FRED."""
        return self._fetch_from_fred({
            "2Y": "DGS2",
            "10Y": "DGS10",
            "30Y": "DGS30"
        }, "treasury")

    def _get_current_fed_rates(self) -> Dict[str, Any]:
        """Gets current Fed rates from FRED."""
        return self._fetch_from_fred({
            "effective_rate": "FEDFUNDS"
        }, "fed_rates")

    def _get_current_forex_rates(self) -> Dict[str, float]:
        """Gets current forex rates from exchange rate API."""
        cache_key = "forex"
        if (cache_key in self.cached_data and 
            datetime.now() - self.cache_timestamp.get(cache_key, datetime.min) < self.cache_validity[cache_key]):
            return self.cached_data[cache_key]
        
        try:
            response = requests.get(self.data_sources["forex"], timeout=10)
            if response.status_code == 200 and response.json().get("rates"):
                rates = response.json()["rates"]
                if all(k in rates for k in ["EUR", "GBP", "JPY"]):
                    forex_rates = {
                        "EUR/USD": 1/rates["EUR"],
                        "GBP/USD": 1/rates["GBP"],
                        "USD/JPY": rates["JPY"]
                    }
                    self.cached_data[cache_key] = forex_rates
                    self.cache_timestamp[cache_key] = datetime.now()
                    print("✅ Fetched live forex rates.")
                    return forex_rates
        except Exception as e:
            print(f"⚠️ Could not fetch forex rates: {e}")
        return {}

    def _get_current_dxy_index(self) -> Dict[str, Any]:
        """Gets current DXY index value."""
        cache_key = "dxy"
        if (cache_key in self.cached_data and 
            datetime.now() - self.cache_timestamp.get(cache_key, datetime.min) < self.cache_validity[cache_key]):
            return self.cached_data[cache_key]
        
        try:
            response = requests.get(self.data_sources["dxy"], timeout=10)
            if response.status_code == 200:
                data = response.json()
                dxy_value = data.get('data', {}).get('1', {}).get('quotes', {}).get('USD', {}).get('price')
                if dxy_value:
                    dxy_data = {
                        'current': float(dxy_value),
                        'date': datetime.now().strftime('%Y-%m-%d')
                    }
                    self.cached_data[cache_key] = dxy_data
                    self.cache_timestamp[cache_key] = datetime.now()
                    print(f"✅ Fetched live DXY index: {dxy_data['current']}")
                    return dxy_data
        except Exception as e:
            print(f"⚠️ Could not fetch DXY index: {e}")
        return {}


if __name__ == "__main__":
    # Test harness - requires FRED_API_KEY environment variable
    print("--- Running EconomicDataValidator Test ---")
    validator = EconomicDataValidator()
    
    sample_article = """
    The latest market analysis shows the dollar index (DXY) holding strong at 104.5. 
    Meanwhile, the EUR/USD pair is trading around 1.0850. 
    Recent reports indicate a headline inflation rate of 3.1% and core inflation at 3.8%. 
    The unemployment rate was last reported at 3.9%, with initial claims at 215,000. 
    In the bond market, the 10-year Treasury yield is currently at 4.2%.
    The effective federal funds rate is stable at 5.33%.
    """
    
    validation_results = validator.validate_article_data(sample_article)
    print("\n--- Validation Results ---")
    print(validation_results)
    print("--- Test Complete ---")
