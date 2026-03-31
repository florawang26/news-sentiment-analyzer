"""
Example usage of the News API classes.

Before running this code:
1. Get your API key from https://newsapi.org/register
2. Make sure to not push it to Github!
"""
from datetime import datetime, timedelta
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.search_news import SearchNews
from src.news_processor import NewsProcessor
from src.sentiment_analyzer import SentimentAnalyzer


def main() -> None:
    """the main"""
    # Initialize the news searcher
    # Make sure you have your API key in 'api_key.txt'
    searcher = SearchNews('key.txt')
    # Initialize the processor
    processor = NewsProcessor()
    # Initialize sentiment analyzer (uses OPENAI_API_KEY when available)
    analyzer = SentimentAnalyzer()
    # Example 1: Get top headlines
    print("Getting top headlines...")
    headlines = searcher.get_top_headlines("technology")
    print(f"Found {len(headlines)} headlines")
    # Example 2: Convert to DataFrame
    print("\nConverting to DataFrame...")
    df = processor.to_df(headlines)
    print(df.head())
    # Example 3: Filter articles (only articles with authors)
    print("\nFiltering articles with authors...")
    df_with_authors = processor.to_df(
        headlines,
        filter_func=lambda article: article.author is not None
    )
    print(f"Articles with authors: {len(df_with_authors)}")
    # Example 4: Sort by publication date
    print("\nSorting by publication date...")
    df_sorted = processor.to_df(
        headlines,
        sort_by=lambda article: article.published_at
    )
    print("Sorted DataFrame created")
    print(df_sorted.head())

    # Example 5: Plot word popularity
    print("\nPlotting word popularity...")
    processor.plot_word_popularity(headlines, "AI")

    # Example 6: Search everything for a specific term
    print("\nSearching everything for 'climate change'...")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    climate_articles = searcher.get_everything(yesterday, date=None,
                                               language ='en', domains = ["climate change"])
    print(f"Found {len(climate_articles)} articles about climate change")

    # Example 7: Run sentiment analysis and print visible results
    print("\nSentiment labels for top headlines:")
    for article in headlines:
        text = article.title or ""
        result = analyzer.analyze(text)
        print(f"{result.label.upper()}: {text[:60]}")


if __name__ == "__main__":
    main()
