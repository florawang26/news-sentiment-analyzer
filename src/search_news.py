"""search_news"""
import requests
from src.article import Article
from typing import Optional, List, Dict, Any
import os



class SearchNews:
    """
    Class to interact with the News API and retrieve news articles.
    """

    def __init__(self, api_key: str) -> None:
        """
        Initialize SearchNews by reading API key from file.

        Args:
            api_key_file: Path to file containing the API key
        """
        if os.path.exists(api_key):
            with open(api_key, 'r', encoding='utf-8') as f:
            # It's assumed our file contains a single line,
            # with our API key
                self._api_key = f.read().strip()
        else:
            raise FileNotFoundError(f"The path '{api_key}' does not exist.")

    def get_top_headlines(self, *terms: str) -> List[Article]:
        """
        Get top headlines from the News API.

        Args:
            date: Optional date filter (YYYY-MM-DD format)
            domain: Optional domain filter (e.g., 'bbc.co.uk')
            language: Optional language filter (e.g., 'en')
            *terms: Variable number of search terms

        Returns:
            List of Article objects
        """
        params = {
        "apiKey": self._api_key,
        "q": " ".join(terms)
        }

        response = self._make_request("top-headlines", params)
        return self._create_articles_from_response(response)

    def get_everything(
        self,
        *terms: str,
        date: Optional[str] = None,
        domains: Optional[List[str]] = None,
        language: Optional[str] = None,
    ) -> List[Article]:
        """
        Get everything from the News API.

        Args:
            date: Optional date filter (YYYY-MM-DD format)
            domain: Optional domain filter (e.g., 'bbc.co.uk')
            language: Optional language filter (e.g., 'en')
            *terms: Variable number of search terms

        Returns:
            List of Article objects
        """
        params = {'apiKey': self._api_key}
        if date is not None:
            params["from"] = date
        if domains is not None:
            params["domains"] = ",".join(domains)
        if language is not None:
            params["language"] = language
        if terms:
            params["q"] = " ".join(terms)
        response = self._make_request("everything",params)
        return self._create_articles_from_response(response)

    def _make_request(self, endpoint: str, params: Dict[str, str]) -> Any:
        """
        Helper method to make API requests.

        Args:
            endpoint: API endpoint (e.g., 'top-headlines')
            params: Query parameters for the request

        Returns:
            Dictionary of JSON response
        """
        r = requests.get("https://newsapi.org/v2/"+endpoint, params=params, timeout=10)
        return r.json()

    def _create_articles_from_response(self, response_data: Dict[str, Any]) -> List[Article]:
        """
        Helper method to create Article objects from API response.

        Args:
            response_data: JSON response from API

        Returns:
            List of Article objects
        """
        articles = []
        for a in response_data["articles"]:
            articles.append(
            Article(
                    source=a.get("source", {}).get("name"),
                    author=a.get("author"),
                    title=a.get("title"),
                    description=a.get("description"),
                    url=a.get("url"),
                    published_at=a.get("publishedAt"),
                    content=a.get("content"),
                ))
        return articles
