"""tests for the news processor class"""
import unittest
import pandas as pd
from src.article import Article
from src.news_processor import NewsProcessor

class TestNewsProcessor(unittest.TestCase):
    """class to test the methods inside of newsprocessor"""
    def setUp(self) -> None:
        """Create fake data and processor for testing"""
        self.processor = NewsProcessor()
        self.articles = [
            Article(
                url="https://example.com/news1",
                source="Tech News",
                author="Alice",
                title="AI revolution in 2025",
                description="How AI is changing the world.",
                published_at="2025-10-23T12:00:00Z",
                content="AI will shape the future."
            ),
            Article(
                url="https://example.com/news2",
                source="World Daily",
                author="Bob",
                title="New step towards peace",
                description="Global leaders meet for peace talks.",
                published_at="2025-10-24T09:00:00Z",
                content="Leaders are hopeful for a new era."
            )
        ]

    def test_to_df(self) -> None:
        """Test conversion from Article objects to DataFrame"""
        df = self.processor.to_df(self.articles)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 2)
        self.assertIn("title", df.columns)
        self.assertEqual(df.loc[0, "title"], "AI revolution in 2025")

    def test_plot_word_popularity_runs(self) -> None:
        """Test that plot_word_popularity runs without errors"""
        self.processor.plot_word_popularity(self.articles, "AI")
