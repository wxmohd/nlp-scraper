import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime
import os
import uuid

class GuardianNewsScraper:
    def __init__(self):
        self.base_url = "https://www.theguardian.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.6'
        }
        self.articles = []

    def get_article_links (self, category_url):
            """Get article links from a Guardian category page"""
            print(f"\n Fetching article links from {category_url}...")
            try:
                response = requests.get(category_url, headers=self.headers, timeout=30)
                response.raise_for_status()
                soup = BeautifulSoup(response.content, 'html.parser')

                links = []
                for link in soup.find_all('a', href = True):
                    href = link['href']

                    if href.startswith('/'):
                        full_url = f"https://www.theguardian.com{href}"
                    elif href.startswith('http'):
                        full_url = href
                    else:
                        continue
                    if full_url not in links and 'theguardian.com' in full_url and '/20' in full_url:
                        if not any(x in full_url for x in ['/live/', '/gallery/', '/video/', '/audio/', '/ng-interactive/' ]):
                            links.append(full_url)
                print(f"Found {len(links)} potential article links")
                return links[:50]

            except Exception as e:
                    print(f"Error fetching links: {e}")
                    return []

    def scrape_article(self, url):
            """Scrape a single Guardian article"""
            print(f"\n{len(self.articles)+1}. Scraping{url}")
            print("  Requesting...")

            try:
                response = requests.get(url, headers=self.headers, timeout=30)
                response.raise_for_status()
                print("  Parsing...")

                soup = BeautifulSoup(response.content, 'html.parser')

                headline = soup.find('h1')
                headline_text = headline.get_text(strip=True) if headline else "No headline"

                body_paragraphs = []
                article_body = soup.find('div', {'id': 'maincontent'}) or soup.find('div', class_=lambda x: x and 'article-body' in x)

                if article_body:
                    paragraphs = article_body.find_all('p', class_=lambda x: x != 'meta' if x else True)
                    body_paragraphs = [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True) and len (p.get_text(strip=True)) > 30]
        
                if not body_paragraphs:
                    paragraphs = soup.find_all('p')
                    body_paragraphs = [p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 50]

                body_text = ' '.join(body_paragraphs)
                date_tag = soup.find('time')
                date_str = date_tag.get('datetime', datetime.now().isoformat()) if date_tag else datetime.now().isoformat()

                article_data = {
                'id': str(uuid.uuid4()),
                'url': url,
                'date': date_str,
                'headline': headline_text,
                'body': body_text
                }

                if len(body_text) > 100 and headline_text != "No headline":
                    self.articles.append(article_data)
                    print(f"Saved: {headline_text[:60]}")
                    return True
                else:
                    print(f"Skipped: Insufficient content")
                    return False

            except Exception as e:
             print(f"error: {e}")
             return False

    def scrape_category(self, category_name, category_url, target_count=60):
        """Scrape articles from a specific category"""
        print(f"\n{'='*70}")
        print(f"SCRAPING CATEGORY: {category_name.upper()}")
        print(f"{'='*70}")
        
        links = self.get_article_links(category_url)
        scraped = 0

        for link in links:
            if scraped >= target_count:
                break
            if self.scrape_article(link):
                scraped += 1
                # Save incrementally every 10 articles
                if scraped % 10 == 0:
                    self.save_to_json()
                    print(f"  [Progress saved: {self.get_total_count()} total articles]")

            time.sleep(2)
        print(f"\n Scraped {scraped} articles from {category_name}")
        return scraped

    def get_total_count(self, filename='data/scraped_articles.json'):
        """Get total count of articles including existing ones"""
        if os.path.exists(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    existing = json.load(f)
                return len(existing)
            except:
                return 0
        return 0

    def save_to_json (self, filename='data/scraped_articles.json', verbose=True):
        """Save scraped articles to JSON file"""
        os.makedirs('data', exist_ok=True)

        # Load existing articles if file exists
        existing_articles = []
        if os.path.exists(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    existing_articles = json.load(f)
                if verbose:
                    print(f"Loaded {len(existing_articles)} existing articles")
            except:
                pass
        
        # Combine existing and new articles
        all_articles = existing_articles + self.articles
        
        # Remove duplicates based on URL
        seen_urls = set()
        unique_articles = []
        for article in all_articles:
            if article['url'] not in seen_urls:
                seen_urls.add(article['url'])
                unique_articles.append(article)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(unique_articles, f, indent=2, ensure_ascii=False)
        
        if verbose:
            print(f"\n{'='*70}")
            print(f" SAVED {len(unique_articles)} total articles to {filename}")
            print(f" ({len(self.articles)} new, {len(existing_articles)} existing)")
            print(f"\n{'='*70}")

    def run(self):
        """Main Scraping workflow"""
        print("\n"+ "="*70)
        print("THE GUARDIAN NEWS SCRAPER")
        print('='*70)
        print("\nTarget: 300+ articles")
        print("Articles are saved incrementally - safe to stop with Ctrl+C")
        print('='*70)

        categories = {
        'business': 'https://www.theguardian.com/business',
        'technology': 'https://www.theguardian.com/technology',
        'politics': 'https://www.theguardian.com/politics',
        'culture': 'https://www.theguardian.com/culture',
        'sport': 'https://www.theguardian.com/sport',
        'world': 'https://www.theguardian.com/world',
        'environment': 'https://www.theguardian.com/environment',
        'science': 'https://www.theguardian.com/science',
        'media': 'https://www.theguardian.com/media',
        'education': 'https://www.theguardian.com/education'
        }

        target_per_category = 60

        try:
            for category_name, category_url in categories.items():
                total_count = self.get_total_count()
                print(f"\n[TOTAL ARTICLES SO FAR: {total_count}]")
                
                if total_count >= 300:
                    print(f"\n{'='*70}")
                    print(f"✓ TARGET REACHED: {total_count} articles scraped!")
                    print(f"You can stop the scraper now (Ctrl+C) or continue for more.")
                    print(f"{'='*70}")
                
                self.scrape_category(category_name, category_url, target_per_category)
                
                # Save after each category
                if self.articles:
                    self.save_to_json(verbose=False)
                    total_count = self.get_total_count()
                    print(f"[Category complete. Total: {total_count} articles saved]")

        except KeyboardInterrupt:
            print(f"\n\n{'='*70}")
            print("SCRAPER STOPPED BY USER")
            print(f"{'='*70}")
        
        finally:
            # Final save
            if self.articles:
                self.save_to_json()
            
            total_count = self.get_total_count()
            print(f"\n{'='*70}")
            print(f"SCRAPING COMPLETE")
            # print(f"Total articles saved: {total_count}")
            print(f"{'='*70}")

if __name__ == "__main__":
    scraper = GuardianNewsScraper()
    scraper.run()