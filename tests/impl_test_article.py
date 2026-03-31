"""test for te class article"""
import unittest
import sys
from src.article import Article
sys.path.append('.')

class TestArticle(unittest.TestCase):
    """tests for the class of article"""
    def setUp(self) -> None:
        self.article = Article(
            url="https://example.com/ai-revolution",
            source="Tech News",
            author="John Doe",
            title="AI Revolution",
            description="AI is transforming industries around the world.",
            published_at="2025-10-23",
            content="Artificial intelligence is rapidly advancing..."
        )
    def test_str(self) -> None:
        """test str method of the class article"""
        expected = "AI Revolution by John Doe from Tech News on 2025-10-23"
        self.assertEqual(str(self.article), expected)

    def test_repr(self) -> None:
        """test repr method of the class article"""
        expected = "Article(title='AI Revolution', " \
        "author='John Doe', source='Tech News', publishedAt='2025-10-23')"
        self.assertEqual(repr(self.article), expected)
