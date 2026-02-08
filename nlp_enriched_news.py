import json
import pandas as pd
import spacy
import pickle
from nltk.sentiment import SentimentIntensityAnalyzer
from sentence_transformers import SentenceTransformer
from scipy.spatial.distance import cosine
import numpy as np

import warnings
warnings.filterwarnings('ignore')

class NLPEnricher:
    def __init__(self):
        self.nlp = spacy.load('en_core_web_sm')
        with open('results/topic_classifier.pkl', 'rb') as f:
            self.topic_classifier = pickle.load(f)

        self.sia = SentimentIntensityAnalyzer()
        self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        self.scandal_keywords = [
            'pollution', 'environmental disaster', 'toxic waste',
            'deforestation', 'oil spill', 'chemical leak'
        ]

    def detect_entities(self, text):
        doc = self.nlp(text)
        orgs = [ent.text for ent in doc.ents if ent.label_ == 'ORG']
        return list(set(orgs))
    
    def classify_topic(self, text):
        topic = self.topic_classifier.predict([text])[0]
        return topic

    def analyze_sentiment(self, text):
        scores = self.sia.polarity_scores(text)
        return scores['compound']

    def detect_scandal(self, text, entities):
        doc = self.nlp(text)
        sentences = [sent.text for sent in doc.sents]

        entity_sentences = [s for s in sentences if any(e in s for e in entities)]
        if not entity_sentences:
            return float('inf')

        keyword_embeddings = self.embedder.encode(self.scandal_keywords)
        sentence_embeddings = self.embedder.encode(entity_sentences)
        min_distance = float('inf')

        for sent_emb in sentence_embeddings:
            for key_emb in keyword_embeddings:
                dist = cosine(sent_emb, key_emb)
                min_distance = min(min_distance, dist)
            return min_distance

    def process_articles(self, json_file):
        with open(json_file, 'r', encoding='utf-8') as f:
            articles = json.load(f)

        results = []
        for article in articles:
            print(f"\nEnriching {article['url']}:")
            full_text = article['headline'] + ' ' + article['body']

            print(f"---------- DETECT ENTITIES ----------")
            orgs = self.detect_entities(full_text)
            if orgs:
                org_list = ', '.join(orgs[:10])  # Show first 5 companies
                print(f"Detected {len(orgs)} companies which are {org_list}")
            else:
                print(f"Detected 0 companies")

            print(f"---------- TOPIC DETECTION ----------")
            topic = self.classify_topic(full_text)
            print(f"The topic is: {topic}")

            print(f"---------- SENTIMENT ANALYSIS ----------")
            sentiment = self.analyze_sentiment(full_text)
            print(f"Sentiment: {sentiment}")

            print(f"---------- SCANDAL DETECTION ----------")
            if orgs:
                print(f"Computing embeddings and distance...")
                scandal_dist = self.detect_scandal(full_text, orgs)
                if scandal_dist < 0.6:  # Low distance = high scandal likelihood
                    print(f"Environmental scandal detected for {orgs[0]}")
            else:
                scandal_dist = float('inf')

            results.append({
                'id': article['id'],
                'url': article['url'],
                'date':article['date'],
                'headline': article['headline'],
                'body': article['body'],
                'org': orgs,
                'topics': topic,
                'sentiment': sentiment,
                'scandal_distance':scandal_dist,
                'top_10': False
            })

        df = pd.DataFrame(results)
        df = df.sort_values('scandal_distance')
        df.loc[df.index[:10], 'top_10'] = True

        df.to_csv('results/enhanced_news.csv', index=False)
        print(f"Saved {len(df)} enriched articles")

        
if __name__ == "__main__":
    try:
        enricher = NLPEnricher()
        enricher.process_articles('data/scraped_articles.json')
    except KeyboardInterrupt:
        print("\n\nProcessing stopped by user (Ctrl+C)")
        print("Note: Progress is only saved at the end. Run again to complete.")