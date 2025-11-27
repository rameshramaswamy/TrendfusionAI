from abc import ABC, abstractmethod
from typing import List, Dict, Any

class TrendProvider(ABC):
    """
    Abstract Interface for any Trend Source (Google, Pinterest, Nielsen).
    """
    
    @abstractmethod
    def fetch_trends(self, seed_keywords: List[str]) -> List[Dict[str, Any]]:
        """
        Returns a list of trending topics based on seed keywords.
        Output format: [{'topic': 'Yuzu', 'growth': 150, 'source': 'Google'}]
        """
        pass