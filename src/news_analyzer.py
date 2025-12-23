from openai import OpenAI
import json
import os
from typing import List, Dict


class NewsAnalyzer:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-4o-mini"  # Più economico, ottimo per questo task
        
    def analyze_relevance(self, articles: List[Dict]) -> List[Dict]:
        """
        Analizza rilevanza articoli per integrazione europea e politica estera UE
        """
        if not articles:
            return []
        
        # Processa in batch per ottimizzare costi
        batch_size = 10
        analyzed_articles = []
        
        for i in range(0, len(articles), batch_size):
            batch = articles[i:i+batch_size]
            
            prompt = self._create_relevance_prompt(batch)
            
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self._get_system_prompt()},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                )
                
                result = json.loads(response.choices[0].message.content)
                
                # Aggiungi analisi agli articoli originali
                for idx, article_analysis in enumerate(result.get('articles', [])):
                    if article_analysis['is_relevant']:
                        original_article = batch[idx].copy()
                        original_article['relevance_score'] = article_analysis['relevance_score']
                        original_article['relevance_reason'] = article_analysis['reason']
                        original_article['category'] = article_analysis['category']
                        original_article['pro_european_perspective'] = article_analysis['pro_european_perspective']
                        analyzed_articles.append(original_article)
                        
            except Exception as e:
                print(f"Error analyzing batch: {str(e)}")
                continue
        
        # Ordina per rilevanza
        analyzed_articles.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        print(f"Selected {len(analyzed_articles)} highly relevant articles")
        return analyzed_articles
    
    def create_detailed_summaries(self, articles: List[Dict]) -> List[Dict]:
        """
        Crea riassunti dettagliati e analisi per ogni articolo
        """
        articles_with_summaries = []
        
        for article in articles:
            try:
                prompt = f"""
Analizza questo articolo sulla politica europea:

Titolo: {article['title']}
Descrizione: {article['description']}
Fonte: {article['source']}
Categoria: {article['category']}

Fornisci:
1. Un riassunto dettagliato (150-200 parole)
2. Analisi dell'impatto sull'integrazione europea
3. Implicazioni per la politica estera UE
4. Prospettiva federalista (cosa significa per il progetto di Europa federale)
5. Punti chiave (3-5 bullet points)

Formato JSON:
{{
  "summary": "riassunto dettagliato",
  "integration_impact": "analisi impatto integrazione",
  "foreign_policy_implications": "implicazioni politica estera",
  "federalist_perspective": "prospettiva federalista",
  "key_points": ["punto 1", "punto 2", ...]
}}
"""
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": "Sei un esperto analista di politica europea con orientamento pro-integrazione e federalista."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.4,
                    response_format={"type": "json_object"}
                )
                
                analysis = json.loads(response.choices[0].message.content)
                article['detailed_analysis'] = analysis
                articles_with_summaries.append(article)
                
            except Exception as e:
                print(f"Error creating summary for article: {str(e)}")
                continue
        
        return articles_with_summaries
    
    def _get_system_prompt(self) -> str:
        return """Sei un esperto analista di politica europea specializzato in:
- Integrazione europea e federalismo
- Politica estera dell'Unione Europea
- Sviluppi istituzionali UE

Il tuo compito è identificare notizie rilevanti per l'integrazione europea, con focus particolare su:
- Iniziative pro-integrazione
- Politica estera comune
- Difesa europea
- Allargamento UE
- Riforme istituzionali
- Sovranità condivisa
- Prospettive federaliste

Valuta la rilevanza da 0 a 10, dove 10 è massimamente rilevante per l'integrazione europea."""

    def _create_relevance_prompt(self, articles: List[Dict]) -> str:
        articles_text = ""
        for idx, article in enumerate(articles):
            articles_text += f"""
Articolo {idx}:
Titolo: {article['title']}
Descrizione: {article['description'][:300]}
Fonte: {article['source']}
---
"""
        
        return f"""Analizza questi articoli e determina quali sono rilevanti per l'integrazione europea e la politica estera UE.

{articles_text}

Per ogni articolo, rispondi in formato JSON:
{{
  "articles": [
    {{
      "article_index": 0,
      "is_relevant": true/false,
      "relevance_score": 0-10,
      "reason": "breve spiegazione",
      "category": "una tra: Integrazione/Politica Estera/Difesa/Economia/Allargamento/Istituzioni/Altro",
      "pro_european_perspective": true/false
    }}
  ]
}}

Criteri di rilevanza:
- Focus su integrazione europea, federalismo, politica estera UE
- Priorità a notizie pro-integrazione
- Escludere notizie puramente nazionali senza impatto UE
- Includere sviluppi istituzionali e di policy"""