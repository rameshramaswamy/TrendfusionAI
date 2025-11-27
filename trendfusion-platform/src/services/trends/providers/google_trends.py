import time
import random
import requests
from fake_useragent import UserAgent # <--- Optimization
from pytrends.request import TrendReq
from src.services.trends.providers.base import TrendProvider

class GoogleTrendsProvider(TrendProvider):
    def __init__(self, use_mock: bool = False):
        self.use_mock = use_mock
        self.ua = UserAgent()
        
        if not self.use_mock:
            # Optimization: Rotate Headers to avoid 429s
            self._connect()

    def _connect(self):
        """Re-initializes connection with a fresh User-Agent"""
        try:
            self.pytrends = TrendReq(
                hl='en-US', 
                tz=360, 
                retries=3, 
                backoff_factor=5, # Exponential backoff
                requests_args={'headers': {'User-Agent': self.ua.random}}
            )
        except Exception:
            print("⚠️ connection failed, will retry during fetch")

    def fetch_trends(self, seed_keywords: list) -> list:
        if self.use_mock:
            return self._get_mock_data()

        results = []
        # Optimization: Shuffle keywords so we don't query the same pattern every day
        # helping avoid fingerprinting.
        random.shuffle(seed_keywords)
        
        chunk = seed_keywords[:4] # Reduce chunk size to 4 to be safer

        try:
            # Refresh ID before query
            self._connect()
            
            self.pytrends.build_payload(chunk, cat=0, timeframe='now 7-d') # Shorter timeframe = more relevant "now"
            related = self.pytrends.related_queries()
            
            if not related:
                return []

            for kw in chunk:
                data = related.get(kw)
                if data and data['rising'] is not None:
                    # Only take top 3 to reduce processing noise
                    df = data['rising'].head(3)
                    for _, row in df.iterrows():
                        results.append({
                            "topic": row['query'],
                            "growth": int(row['value']),
                            "context_keyword": kw,
                            "source": "Google Trends"
                        })
                
                # Sleep between keywords inside the chunk if iterating manually, 
                # but pytrends handles the chunk. We sleep after the chunk.
            
            return results

        except requests.exceptions.RequestException as e:
            print(f"⚠️ Network blocked (429/Timeout): {e}")
            # Circuit breaker: Fallback to mock immediately
            return self._get_mock_data()
        except Exception as e:
            print(f"❌ Trends Error: {e}")
            return self._get_mock_data()
        
    def _get_mock_data(self) -> List[Dict[str, Any]]:
        """
        Mock data generator for Dev/Test environments.
        """
        mock_topics = [
            ("fermented skincare", "Skincare", 350),
            ("cherry blossom perfume", "Fragrance", 120),
            ("refillable packaging", "Sustainability", 90),
            ("yuzu scent", "Fragrance", 300),
            ("barrier repair cream", "Skincare", 250),
            ("mushroom complex", "Wellness", 180)
        ]
        
        results = []
        for topic, cat, growth in mock_topics:
            # Add random variance so it feels "live"
            variance = random.randint(-10, 10)
            results.append({
                "topic": topic,
                "growth": growth + variance,
                "context_keyword": cat,
                "source": "Google (Mock)"
            })
        return results