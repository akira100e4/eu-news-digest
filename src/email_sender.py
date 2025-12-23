import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List, Dict
import os


class EmailSender:
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.sender_email = os.getenv('SENDER_EMAIL')
        self.sender_password = os.getenv('SENDER_PASSWORD')
        self.recipient_email = os.getenv('RECIPIENT_EMAIL')
        
    def create_digest_html(self, articles: List[Dict]) -> str:
        """Crea HTML della rassegna stampa"""
        
        # Raggruppa per categoria
        categories = {}
        for article in articles:
            cat = article.get('category', 'Altro')
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(article)
        
        # Ordine delle categorie
        category_order = [
            'Politica Estera', 'Integrazione', 'Difesa', 
            'Istituzioni', 'Economia', 'Allargamento', 'Altro'
        ]
        
        articles_html = ""
        
        for category in category_order:
            if category not in categories:
                continue
            
            articles_html += f"""
            <div class="category-section">
                <h2 class="category-title">{category}</h2>
            """
            
            for article in categories[category]:
                analysis = article.get('detailed_analysis', {})
                
                # Key points formatting
                key_points_html = ""
                if analysis.get('key_points'):
                    key_points_html = "<ul class='key-points'>"
                    for point in analysis['key_points']:
                        key_points_html += f"<li>{point}</li>"
                    key_points_html += "</ul>"
                
                articles_html += f"""
                <div class="article-card">
                    <div class="article-header">
                        <h3 class="article-title">
                            <a href="{article['url']}" target="_blank">{article['title']}</a>
                        </h3>
                        <div class="article-meta">
                            <span class="source">{article['source']}</span>
                            <span class="separator">•</span>
                            <span class="date">{self._format_date(article['published_at'])}</span>
                            <span class="separator">•</span>
                            <span class="relevance">Rilevanza: {article.get('relevance_score', 'N/A')}/10</span>
                        </div>
                    </div>
                    
                    <div class="article-summary">
                        <h4>Riassunto</h4>
                        <p>{analysis.get('summary', 'N/A')}</p>
                    </div>
                    
                    {key_points_html}
                    
                    <div class="article-analysis">
                        <div class="analysis-section">
                            <h5>📊 Impatto sull'Integrazione</h5>
                            <p>{analysis.get('integration_impact', 'N/A')}</p>
                        </div>
                        
                        <div class="analysis-section">
                            <h5>🌍 Implicazioni Politica Estera</h5>
                            <p>{analysis.get('foreign_policy_implications', 'N/A')}</p>
                        </div>
                        
                        <div class="analysis-section">
                            <h5>🇪🇺 Prospettiva Federalista</h5>
                            <p>{analysis.get('federalist_perspective', 'N/A')}</p>
                        </div>
                    </div>
                    
                    <div class="article-footer">
                        <a href="{article['url']}" target="_blank" class="read-more">Leggi articolo completo →</a>
                    </div>
                </div>
                """
            
            articles_html += "</div>"
        
        # Template completo
        html = f"""
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rassegna Stampa UE</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #003399 0%, #0066cc 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            text-align: center;
        }}
        .header h1 {{
            margin: 0 0 10px 0;
            font-size: 32px;
        }}
        .header .subtitle {{
            font-size: 16px;
            opacity: 0.9;
        }}
        .stats {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .category-section {{
            margin-bottom: 40px;
        }}
        .category-title {{
            color: #003399;
            border-bottom: 3px solid #0066cc;
            padding-bottom: 10px;
            margin-bottom: 20px;
            font-size: 24px;
        }}
        .article-card {{
            background: white;
            padding: 25px;
            margin-bottom: 25px;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            border-left: 4px solid #0066cc;
        }}
        .article-header {{
            margin-bottom: 15px;
        }}
        .article-title {{
            margin: 0 0 10px 0;
            font-size: 20px;
        }}
        .article-title a {{
            color: #003399;
            text-decoration: none;
        }}
        .article-title a:hover {{
            color: #0066cc;
            text-decoration: underline;
        }}
        .article-meta {{
            color: #666;
            font-size: 14px;
        }}
        .article-meta .separator {{
            margin: 0 8px;
        }}
        .source {{
            font-weight: 600;
            color: #0066cc;
        }}
        .relevance {{
            background: #e6f2ff;
            padding: 2px 8px;
            border-radius: 4px;
            font-weight: 600;
        }}
        .article-summary {{
            margin: 20px 0;
            padding: 15px;
            background: #f9f9f9;
            border-radius: 6px;
        }}
        .article-summary h4 {{
            margin: 0 0 10px 0;
            color: #003399;
            font-size: 16px;
        }}
        .key-points {{
            margin: 15px 0;
            padding-left: 20px;
        }}
        .key-points li {{
            margin: 8px 0;
            color: #555;
        }}
        .article-analysis {{
            margin: 20px 0;
        }}
        .analysis-section {{
            margin: 15px 0;
            padding: 12px;
            background: #f0f7ff;
            border-radius: 6px;
        }}
        .analysis-section h5 {{
            margin: 0 0 8px 0;
            color: #003399;
            font-size: 15px;
        }}
        .analysis-section p {{
            margin: 0;
            font-size: 14px;
            color: #555;
        }}
        .article-footer {{
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #eee;
        }}
        .read-more {{
            color: #0066cc;
            text-decoration: none;
            font-weight: 600;
            font-size: 14px;
        }}
        .read-more:hover {{
            text-decoration: underline;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #666;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🇪🇺 Rassegna Stampa Europa</h1>
        <div class="subtitle">
            Notizie su Integrazione Europea e Politica Estera UE
        </div>
        <div class="subtitle">
            {self._format_date(datetime.now().isoformat())}
        </div>
    </div>
    
    <div class="stats">
        <strong>{len(articles)} articoli selezionati</strong> dalle ultime 48 ore
    </div>
    
    {articles_html}
    
    <div class="footer">
        <p>Questa rassegna è generata automaticamente ogni 48 ore</p>
        <p>Fonti: Euractiv, Politico Europe, EU Observer, e altre testate europee</p>
    </div>
</body>
</html>
        """
        
        return html
    
    def send_digest(self, articles: List[Dict]) -> bool:
        """Invia la rassegna stampa via email"""
        try:
            # Crea messaggio
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🇪🇺 Rassegna Stampa Europa - {datetime.now().strftime('%d/%m/%Y')}"
            msg['From'] = self.sender_email
            msg['To'] = self.recipient_email
            
            # Crea HTML
            html_content = self.create_digest_html(articles)
            
            # Crea versione testo plain (fallback)
            text_content = f"Rassegna Stampa Europa - {len(articles)} articoli\n\n"
            text_content += "Visualizza questa email in un client che supporta HTML per la versione completa.\n\n"
            
            # Attach parts
            part1 = MIMEText(text_content, 'plain')
            part2 = MIMEText(html_content, 'html')
            msg.attach(part1)
            msg.attach(part2)
            
            # Invia email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            print(f"Email sent successfully to {self.recipient_email}")
            return True
            
        except Exception as e:
            print(f"Error sending email: {str(e)}")
            return False
    
    def _format_date(self, date_str: str) -> str:
        """Formatta data in formato leggibile"""
        try:
            dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            return dt.strftime('%d/%m/%Y %H:%M')
        except:
            return date_str