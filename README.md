# News Sentiment Analyzer

A Python project that fetches live news with NewsAPI, classifies article sentiment with OpenAI (plus local fallback), and visualizes sentiment trends over time with Pandas and Matplotlib.

## Features

- Live news ingestion from NewsAPI (top headlines and custom search).
- Hybrid sentiment analysis:
	- OpenAI-based sentiment classification when API key is available.
	- Lexicon-based fallback when OpenAI is not available.
- Multilingual text support through OpenAI classification.
- Daily sentiment trend aggregation with Pandas.
- Word-popularity and trend visualization with Matplotlib.

## Demo

### Terminal Workflow
![terminal output step 1](demo/image-1.png)
![terminal output step 2](demo/image-2.png)

### Article Sentiment Output
![article sentiment output](demo/article-sentiment-output.png)

### Word Popularity Plot
![word popularity plot](demo/word-popularity-alt.png)

## Tech Stack

- Python
- OpenAI API
- NewsAPI
- Pandas
- Matplotlib

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Create a NewsAPI key:
	 - Register at https://newsapi.org/register
	 - Save the key in `key.txt` at the repository root

3. Create an OpenAI API key:
	 - Create a key at https://platform.openai.com/api-keys
	 - Provide it using one of the following methods:
		 - Set environment variable `OPENAI_API_KEY`
		 - Save it in `openai_key.txt` at the repository root

## Usage

Run the main demo pipeline:

```bash
python src/main.py
```

The script will:

- Fetch top headlines.
- Convert article objects to DataFrame output.
- Filter and sort article sets.
- Plot word popularity.
- Run sentiment analysis and print labels in terminal output.

## Project Layout

```text
news-sentiment-analyzer/
├── src/
│   ├── article.py
│   ├── search_news.py
│   ├── news_processor.py
│   ├── sentiment_analyzer.py
│   └── main.py
├── tests/
│   ├── impl_test_article.py
│   ├── impl_test_news_processor.py
│   └── impl_test_search_news.py
├── demo/
│   └── (screenshots)
├── .gitignore
├── requirements.txt
└── README.md
```