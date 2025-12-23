import feedparser
import requests
from datetime import datetime, timedelta
from typing import List, Dict
import json
import os


class NewsCollector:
    def __init__(self, config_path='config/sources.json'):
        with open(config_path, 'r') as f:
            self.config = json.load(f)
        self.newsapi_key = os.getenv('NEWSAPI_KEY')
        
    def collect_rss_feeds(self, hours_back=48) -> List[Dict]:
        """Raccoglie notizie da feed RSS"""
        all_articles = []
        cutoff_time = datetime.now() - timedelta(hours=hours_back)
        
        for feed in self.config['rss_feeds']:
            try:
                print(f"Fetching RSS from {feed['name']}...")
                parsed = feedparser.parse(feed['url'])
                
                for entry in parsed.entries:
                    # Parse publication date
                    pub_date = None
                    if hasattr(entry, 'published_parsed'):
                        pub_date = datetime(*entry.published_parsed[:6])
                    elif hasattr(entry, 'updated_parsed'):
                        pub_date = datetime(*entry.updated_parsed[:6])
                    
                    # Filter by date
                    if pub_date and pub_date > cutoff_time:
                        article = {
                            'title': entry.get('title', ''),
                            'description': entry.get('summary', ''),
                            'url': entry.get('link', ''),
                            'source': feed['name'],
                            'published_at': pub_date.isoformat(),
                            'priority': feed['priority']
                        }
                        all_articles.append(article)
                        
            except Exception as e:
                print(f"Error fetching {feed['name']}: {str(e)}")
                continue
        
        print(f"Collected {len(all_articles)} articles from RSS feeds")
        return all_articles
    
    def collect_newsapi(self, hours_back=48) -> List[Dict]:
        """Raccoglie notizie da NewsAPI"""
        if not self.newsapi_key or not self.config['newsapi_config']['enabled']:
            print("NewsAPI disabled or no API key")
            return []
        
        all_articles = []
        from_date = (datetime.now() - timedelta(hours=hours_back)).strftime('%Y-%m-%d')
        
        base_url = "https://newsapi.org/v2/everything"
        
        for keyword in self.config['newsapi_config']['keywords']:
            try:
                params = {
                    'q': keyword,
                    'from': from_date,
                    'sortBy': 'publishedAt',
                    'language': 'en',
                    'apiKey': self.newsapi_key,
                    'pageSize': 20
                }
                
                response = requests.get(base_url, params=params)
                data = response.json()
                
                if data['status'] == 'ok':
                    for article in data['articles']:
                        all_articles.append({
                            'title': article['title'],
                            'description': article['description'] or '',
                            'url': article['url'],
                            'source': article['source']['name'],
                            'published_at': article['publishedAt'],
                            'priority': 'medium'
                        })
                        
            except Exception as e:
                print(f"Error with NewsAPI keyword '{keyword}': {str(e)}")
                continue
        
        # Remove duplicates based on URL
        unique_articles = {a['url']: a for a in all_articles}.values()
        print(f"Collected {len(unique_articles)} unique articles from NewsAPI")
        return list(unique_articles)
    
    def basic_filter(self, articles: List[Dict]) -> List[Dict]:
        """Filtraggio base prima dell'analisi OpenAI"""
        filtered = []
        required_keywords = self.config['filtering_keywords']['required']
        
        for article in articles:
            text = f"{article['title']} {article['description']}".lower()
            
            # Check if at least one required keyword is present
            if any(keyword.lower() in text for keyword in required_keywords):
                filtered.append(article)
        
        print(f"Filtered to {len(filtered)} relevant articles")
        return filtered
    
    def collect_all(self, hours_back=48) -> List[Dict]:
        """Raccoglie da tutte le fonti"""
        all_articles = []
        
        # RSS feeds
        all_articles.extend(self.collect_rss_feeds(hours_back))
        
        # NewsAPI
        all_articles.extend(self.collect_newsapi(hours_back))
        
        # Basic filtering
        filtered_articles = self.basic_filter(all_articles)
        
        # Sort by publication date (newest first)
        filtered_articles.sort(
            key=lambda x: x['published_at'], 
            reverse=True
        )
        
        return filtered_articles