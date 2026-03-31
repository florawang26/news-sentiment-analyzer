"""news_processor"""
from collections import defaultdict
from datetime import datetime, date
import re
from typing import List, Callable, Optional, Any

import pandas as pd
import matplotlib.pyplot as plt

from src.article import Article

class NewsProcessor:
    """
    Class to process and visualize news articles data.
    """

    def to_df(self, articles: List[Article],
              sort_by: Optional[Callable[[Article], Any]] = None,
              filter_func: Optional[Callable[[Article], bool]] = None
    ) -> pd.DataFrame:
        """
        Convert list of Article objects to a Pandas DataFrame.

        Args:
            articles: List of Article objects
            sort_by: Optional function to sort rows by
            filter_func: Optional function to filter rows (include rows where function returns True)

        Returns:
            Pandas DataFrame with articles data
        """
        if sort_by:
            articles = sorted(articles, key=sort_by) # sort articles
        if filter_func:
            articles = [article for article in articles if filter_func(article)] # fitering list
        rows = []
        for article in articles:
            rows.append([article.url,article.source, article.author,article.title,
                         article.description,article.published_at
                      ,article.content])
        df = pd.DataFrame(rows, columns = ['url','source',\
            'author', 'title','description', 'published_at','content'])

        return df

    def plot_word_popularity(self, articles: List[Article], search_term: str) -> None:
        """
        Plot the frequency of a search term in article titles over time.

        Args:
            articles: List of Article objects
            search_term: The term to search for in titles
        """
        matches_by_day = defaultdict(int)
        articles_by_day = defaultdict(int)

        for article in articles:
            day = self._extract_date_from_published_at(article.published_at)
            if day is None or article.title is None:
                continue
            articles_by_day[day] += 1
            matches_by_day[day] += self._count_word_in_title(article.title, search_term)

        if not articles_by_day:
            print("No article dates available for plotting.")
            return

        dates = sorted(articles_by_day.keys())
        match_counts = [matches_by_day[d] for d in dates]

        plt.figure(figsize=(10, 4))
        plt.plot(dates, match_counts, marker='o', linewidth=2,
                 label=f"Occurrences of '{search_term}'")

        # If term is not found in titles, show article volume so graph is still informative.
        if sum(match_counts) == 0:
            volume_counts = [articles_by_day[d] for d in dates]
            plt.plot(dates, volume_counts, marker='x', linestyle='--',
                     label='Articles per day (no term matches)')

        plt.xlabel('Date')
        plt.ylabel('Count')
        plt.title(f"Word popularity over time: '{search_term}'")
        plt.xticks(rotation=45)
        plt.grid(alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.show()

    def _extract_date_from_published_at(self,
                                        published_at: Optional[str]) -> Optional[date]:
        """
        Helper method to extract date from publishedAt timestamp.

        Args:
            published_at: ISO format timestamp string (e.g., '2023-10-01T12:34:56Z')

        Returns:
            Date string in YYYY-MM-DD format, or None if input is None
        """
        # regular expression matching
        format_string = "%Y-%m-%d"
        if published_at:
            day = datetime.strptime(published_at[0:10],format_string)
            return day
        return None

    def _count_word_in_title(self, title: str, search_term: str) -> int:
        """
        Helper method to count occurrences of search term in title.

        Title: Donald trump takes a single step to the right, wow!!!
        search_term: step

        Args:
            title: Article title
            search_term: Term to search for

        Returns:
            Number of occurrences (case-insensitive)
        """
        normalized_title = title.lower()
        normalized_term = search_term.lower().strip()
        if not normalized_term:
            return 0

        # Use word-boundary matching for single-word terms; substring for phrases.
        if " " in normalized_term:
            return 1 if normalized_term in normalized_title else 0

        pattern = rf"\b{re.escape(normalized_term)}\b"
        return len(re.findall(pattern, normalized_title))
