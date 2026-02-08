# NLP-Enriched News Intelligence Platform

An NLP-powered platform that scrapes news articles from The Guardian and performs comprehensive analysis including entity detection, topic classification, sentiment analysis, and scandal detection.

## Project Overview

This project builds an end-to-end news intelligence system that:
1. Scrapes 300+ news articles from The Guardian
2. Detects organizations (ORG entities) mentioned in articles
3. Classifies articles into topics (business, tech, politics, entertainment, sport)
4. Analyzes sentiment of each article
5. Detects potential environmental scandals using embeddings

## Requirements

- Python 3.8+ (i built this with 3.13.5)
- See `requirements.txt` for package dependencies. It functions just like environment.yml.

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

2. Download spaCy language model:
```bash
python -m spacy download en_core_web_sm
```

3. Download NLTK data:
```bash
python -m nltk.downloader vader_lexicon punkt stopwords
```

## Project Structure

```
nlp-scraper/
├── data/
│   ├── scraped_articles.json      # 376 scraped "The Guardian" articles
│   ├── bbc_news_train.csv         # Training data for topic classifier
│   └── bbc_news_tests.csv         # Test data for topic classifier
├── results/
│   ├── enhanced_news.csv          # Final enriched articles output
│   ├── learning_curves.png        # Model training visualization
│   ├── topic_classifier.pkl       # Trained topic classification model
│   └── training_model.py          # Topic classifier training script
├── scraper_news.py                # Guardian news scraper
├── nlp_enriched_news.py           # Main NLP engine
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## Usage

### 1. Scrape News Articles

Run the scraper to collect articles from The Guardian:

```bash
python scraper_news.py
```

This will:
- Scrape articles from 10 categories (business, technology, politics, culture, sport, world, environment, science, media, education)
- **Save articles incrementally** (every 10 articles and after each category)
- Store articles in `data/scraped_articles.json`
- Accumulate articles across multiple runs without duplicates
- **Can be safely stopped with Ctrl+C** once 300+ articles are reached - all progress is saved
- Display clear progress indicators showing total article count

### 2. Train Topic Classifier

Train the topic classification model on BBC news datasets:

```bash
python results/training_model.py
```

This will:
- Train a Naive Bayes classifier on BBC news data
- Achieve **97.01% test accuracy** (exceeds required 95%)
- Save model to `results/topic_classifier.pkl`
- Generate learning curves in `results/learning_curves.png`

### 3. Run NLP Analysis

Process all scraped articles with NLP enrichment:

```bash
python nlp_enriched_news.py
```

This will:
- Detect organizations (ORG entities) using spaCy NER
- Classify topics using the trained model
- Analyze sentiment using NLTK VADER
- Detect environmental scandals using sentence embeddings
- Output enriched data to `results/enhanced_news.csv`

## NLP Components

### 1. Entity Detection
- **Method**: spaCy Named Entity Recognition (NER)
- **Target**: ORG entities (companies, organizations)
- **Output**: List of detected organizations per article

### 2. Topic Classification
- **Method**: TF-IDF + Multinomial Naive Bayes
- **Training Data**: BBC News dataset (train/test split)
- **Categories**: business, tech, politics, entertainment, sport
- **Accuracy**: 97.01% on test set

### 3. Sentiment Analysis
- **Method**: NLTK VADER (pre-trained)
- **Output**: Compound sentiment score (-1 to +1)
  - Negative: < 0
  - Neutral: ≈ 0
  - Positive: > 0

### 4. Scandal Detection
- **Method**: Sentence embeddings + cosine distance
- **Model**: SentenceTransformer ('all-MiniLM-L6-v2')
- **Keywords**: pollution, environmental disaster, toxic waste, deforestation, oil spill, chemical leak
- **Output**: Distance metric (lower = more scandal-related)
- **Top 10**: Articles with lowest scandal distances are flagged

## Technical Details

### Embeddings & Distance Metrics

**Embeddings**: We use SentenceTransformer's 'all-MiniLM-L6-v2' model to convert text into dense vector representations. This model was chosen for:
- Fast inference speed
- Good semantic understanding
- Lightweight (90MB)
- Strong performance on similarity tasks

**Distance Metric**: Cosine distance is used to measure similarity between scandal keywords and article sentences. Cosine distance was chosen because:
- It measures angular similarity, independent of vector magnitude
- Well-suited for high-dimensional embeddings
- Range [0, 2] where 0 = identical, 2 = opposite
- Computationally efficient

The scandal detection process:
1. Extracts sentences containing detected entities
2. Computes embeddings for scandal keywords and entity sentences
3. Calculates minimum cosine distance between all pairs
4. Lower distances indicate higher scandal relevance

## Results

- **Articles Scraped**: 376 unique Guardian articles
- **Topic Classification Accuracy**: 97.01%
- **Organizations Detected**: Varies per article (0-10+)
- **Top 10 Scandals**: Flagged based on lowest scandal distances

## Verification

### Check Total Articles and Columns
```powershell
python -c "import pandas as pd; df = pd.read_csv('results/enhanced_news.csv'); print('Total rows:', len(df)); print('Columns:', list(df.columns))"
```

### View Top 10 Environmental Scandals
```powershell
python -c "import pandas as pd; df = pd.read_csv('results/enhanced_news.csv'); print(df[df['top_10'] == True].sort_values('scandal_distance')[['scandal_distance', 'headline']].to_string())"
```

### Check Sample Article Quality
```powershell
python -c "import pandas as pd; df = pd.read_csv('results/enhanced_news.csv'); row = df.iloc[0]; print('Headline:', row['headline']); print('Topic:', row['topics']); print('Sentiment:', row['sentiment']); print('Orgs:', str(row['org'])[:200])"
```

### View Statistics Summary
```powershell
python -c "import pandas as pd; df = pd.read_csv('results/enhanced_news.csv'); print('Total articles:', len(df)); print('Topic distribution:'); print(df['topics'].value_counts()); print('\nSentiment - Positive:', (df['sentiment'] > 0).sum(), 'Negative:', (df['sentiment'] < 0).sum())"
```

### Open CSV in Excel/Notepad
```powershell
start results\enhanced_news.csv
```

## Notes

- The scraper respects rate limits (2-second delay between requests)
- Articles are deduplicated by URL across runs
- The topic classifier was trained on BBC news data but generalizes well to Guardian articles
- Scandal detection focuses on environmental disasters and corporate responsibility

## License

This project is for educational purposes.
