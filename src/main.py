#!/usr/bin/env python3
"""
EU News Digest - Sistema di rassegna stampa automatica
Raccoglie, analizza e invia notizie sull'integrazione europea
"""

import sys
import os
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from news_collector import NewsCollector
from news_analyzer import NewsAnalyzer
from email_sender import EmailSender


def main():
    """Funzione principale"""
    print("=" * 60)
    print("EU NEWS DIGEST - Starting")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print("=" * 60)
    
    # Verifica variabili d'ambiente
    required_vars = ['OPENAI_API_KEY', 'SENDER_EMAIL', 'SENDER_PASSWORD', 'RECIPIENT_EMAIL']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        sys.exit(1)
    
    try:
        # Step 1: Raccolta notizie
        print("\n📰 STEP 1: Collecting news from sources...")
        collector = NewsCollector()
        raw_articles = collector.collect_all(hours_back=48)
        print(f"✓ Collected {len(raw_articles)} articles")
        
        if not raw_articles:
            print("⚠️  No articles found. Exiting.")
            return
        
        # Step 2: Analisi rilevanza con OpenAI
        print("\n🤖 STEP 2: Analyzing relevance with OpenAI...")
        analyzer = NewsAnalyzer()
        relevant_articles = analyzer.analyze_relevance(raw_articles)
        print(f"✓ Selected {len(relevant_articles)} relevant articles")
        
        if not relevant_articles:
            print("⚠️  No relevant articles found. Exiting.")
            return
        
        # Limita a top 15 articoli per costi
        top_articles = relevant_articles[:15]
        print(f"📊 Processing top {len(top_articles)} articles for detailed analysis")
        
        # Step 3: Crea riassunti dettagliati
        print("\n📝 STEP 3: Creating detailed summaries...")
        articles_with_summaries = analyzer.create_detailed_summaries(top_articles)
        print(f"✓ Created summaries for {len(articles_with_summaries)} articles")
        
        if not articles_with_summaries:
            print("⚠️  No summaries created. Exiting.")
            return
        
        # Step 4: Invia email
        print("\n📧 STEP 4: Sending email digest...")
        sender = EmailSender()
        success = sender.send_digest(articles_with_summaries)
        
        if success:
            print("✓ Email sent successfully!")
        else:
            print("❌ Failed to send email")
            sys.exit(1)
        
        # Summary
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"Total articles collected: {len(raw_articles)}")
        print(f"Relevant articles: {len(relevant_articles)}")
        print(f"Articles with detailed analysis: {len(articles_with_summaries)}")
        print(f"Email sent to: {os.getenv('RECIPIENT_EMAIL')}")
        
        # Categories breakdown
        categories = {}
        for article in articles_with_summaries:
            cat = article.get('category', 'Altro')
            categories[cat] = categories.get(cat, 0) + 1
        
        print("\nBreakdown by category:")
        for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {cat}: {count}")
        
        print("\n✅ Process completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()