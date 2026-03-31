"""test search news"""
import unittest
from src.search_news import SearchNews

class TestSearchNews(unittest.TestCase):
    """class to test search news"""

    def test_init_reads_api_key(self) -> None:
        """Test API key is read correctly from file"""
        try:
            SearchNews("key.text")
        except FileNotFoundError:
            self.fail("Test failed because file not found")

    def test_int_read_api_key_fail(self) -> None:
        """Test the case where api file read fail"""
        with self.assertRaises(FileNotFoundError):
            SearchNews("www.text")
