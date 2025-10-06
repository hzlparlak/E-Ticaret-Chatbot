# app.py (Geliştirilmiş Profesyonel Versiyon)
"""
Ana Flask uygulaması - Gelişmiş UI
"""
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string
from config import Config
from chatbot import ECommerceChatbot

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

chatbot = None

def get_chatbot():
    global chatbot
    if chatbot is None:
        chatbot = ECommerceChatbot()
    return chatbot

# Gelişmiş Profesyonel HTML Template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>E-Ticaret Lojistik AI - Profesyonel Asistan</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary-color: #6366f1;
            --primary-dark: #4f46e5;
            --secondary-color: #ec4899;
            --success-color: #10b981;
            --warning-color: #f59e0b;
            --danger-color: #ef4444;
            --dark-bg: #0f172a;
            --card-bg: #1e293b;
            --text-light: #f1f5f9;
            --text-muted: #94a3b8;
            --border-color: #334155;
        }
        
        * { 
            box-sizing: border-box; 
            margin: 0; 
            padding: 0; 
        }
        
        body { 
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
            color: var(--text-light);
        }
        
        .container { 
            max-width: 1400px; 
            margin: 0 auto; 
            background: rgba(15, 23, 42, 0.95);
            border-radius: 24px; 
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
            overflow: hidden;
            backdrop-filter: blur(20px);
        }
        
        .header {
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
            padding: 40px;
            position: relative;
            overflow: hidden;
        }
        
        .header::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: url('data:image/svg+xml,<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(255,255,255,0.05)" stroke-width="1"/></pattern></defs><rect width="100" height="100" fill="url(%23grid)"/></svg>');
            opacity: 0.5;
        }
        
        .header-content {
            position: relative;
            z-index: 1;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        
        .header-left {
            flex: 1;
        }
        
        .header h1 { 
            font-size: 2.5em; 
            font-weight: 700;
            margin-bottom: 10px;
            background: linear-gradient(135deg, #fff 0%, #e0e7ff 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        .header p {
            font-size: 1.1em;
            opacity: 0.9;
            font-weight: 300;
        }
        
        .header-badge {
            display: inline-block;
            background: rgba(255, 255, 255, 0.2);
            padding: 6px 16px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: 500;
            margin-top: 12px;
            backdrop-filter: blur(10px);
        }
        
        .main-content {
            display: grid;
            grid-template-columns: 1fr 380px;
            gap: 24px;
            padding: 24px;
            min-height: 600px;
        }
        
        .chat-section {
            display: flex;
            flex-direction: column;
            background: var(--card-bg);
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .chat-header {
            background: rgba(99, 102, 241, 0.1);
            padding: 16px 24px;
            border-bottom: 1px solid var(--border-color);
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .status-indicator {
            width: 10px;
            height: 10px;
            background: var(--success-color);
            border-radius: 50%;
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .chat-header-text h3 {
            font-size: 1em;
            font-weight: 600;
            margin-bottom: 2px;
        }
        
        .chat-header-text p {
            font-size: 0.85em;
            color: var(--text-muted);
        }
        
        .chat-box { 
            flex: 1;
            padding: 24px; 
            overflow-y: auto; 
            background: var(--dark-bg);
        }
        
        .chat-box::-webkit-scrollbar {
            width: 8px;
        }
        
        .chat-box::-webkit-scrollbar-track {
            background: var(--card-bg);
        }
        
        .chat-box::-webkit-scrollbar-thumb {
            background: var(--border-color);
            border-radius: 4px;
        }
        
        .message { 
            margin: 16px 0; 
            padding: 16px 20px; 
            border-radius: 16px; 
            max-width: 85%;
            animation: slideIn 0.3s ease-out;
            white-space: pre-wrap;
            line-height: 1.6;
            font-size: 0.95em;
            position: relative;
        }
        
        @keyframes slideIn {
            from { 
                opacity: 0; 
                transform: translateY(10px); 
            }
            to { 
                opacity: 1; 
                transform: translateY(0); 
            }
        }
        
        .user { 
            background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
            color: white; 
            margin-left: auto;
            border-bottom-right-radius: 4px;
            box-shadow: 0 4px 6px rgba(99, 102, 241, 0.3);
        }
        
        .bot { 
            background: var(--card-bg);
            color: var(--text-light);
            margin-right: auto;
            border: 1px solid var(--border-color);
            border-bottom-left-radius: 4px;
        }
        
        .bot::before {
            content: '🤖';
            position: absolute;
            left: -30px;
            font-size: 1.2em;
        }
        
        .loading { 
            background: linear-gradient(90deg, var(--card-bg) 0%, rgba(99, 102, 241, 0.1) 50%, var(--card-bg) 100%);
            background-size: 200% 100%;
            animation: shimmer 2s infinite;
            font-style: italic;
            color: var(--text-muted);
        }
        
        @keyframes shimmer {
            0% { background-position: -200% 0; }
            100% { background-position: 200% 0; }
        }
        
        .input-area { 
            display: flex; 
            gap: 12px;
            padding: 20px 24px;
            background: var(--card-bg);
            border-top: 1px solid var(--border-color);
        }
        
        .input-area input { 
            flex: 1; 
            padding: 14px 20px; 
            border: 2px solid var(--border-color); 
            border-radius: 12px;
            font-size: 0.95em;
            background: var(--dark-bg);
            color: var(--text-light);
            transition: all 0.3s ease;
            font-family: inherit;
        }
        
        .input-area input:focus {
            outline: none;
            border-color: var(--primary-color);
            box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
        }
        
        .input-area input::placeholder {
            color: var(--text-muted);
        }
        
        .input-area button { 
            padding: 14px 32px; 
            background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
            color: white; 
            border: none; 
            border-radius: 12px; 
            cursor: pointer;
            font-size: 0.95em;
            font-weight: 600;
            transition: all 0.3s ease;
            font-family: inherit;
        }
        
        .input-area button:hover:not(:disabled) { 
            transform: translateY(-2px);
            box-shadow: 0 8px 16px rgba(99, 102, 241, 0.4);
        }
        
        .input-area button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }
        
        .sidebar {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }
        
        .stats-grid { 
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
        }
        
        .stat-card { 
            background: var(--card-bg);
            padding: 24px; 
            border-radius: 16px; 
            text-align: center;
            border: 1px solid var(--border-color);
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }
        
        .stat-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, var(--primary-color), var(--secondary-color));
        }
        
        .stat-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 16px rgba(0, 0, 0, 0.2);
            border-color: var(--primary-color);
        }
        
        .stat-card h3 {
            font-size: 0.85em;
            margin-bottom: 12px;
            color: var(--text-muted);
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        .stat-card .number {
            font-size: 2.5em;
            font-weight: 700;
            background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }
        
        .feature-card {
            background: var(--card-bg);
            border-radius: 16px;
            padding: 24px;
            border: 1px solid var(--border-color);
        }
        
        .feature-card h3 {
            font-size: 1.1em;
            margin-bottom: 16px;
            color: var(--text-light);
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .feature-card h3::before {
            content: '⚡';
            font-size: 1.2em;
        }
        
        .feature-card ul {
            list-style: none;
        }
        
        .feature-card li {
            padding: 12px 0;
            color: var(--text-muted);
            border-bottom: 1px solid var(--border-color);
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            gap: 12px;
        }
        
        .feature-card li:last-child {
            border-bottom: none;
        }
        
        .feature-card li:hover {
            color: var(--text-light);
            padding-left: 8px;
        }
        
        .feature-card li::before {
            content: '→';
            color: var(--primary-color);
            font-weight: bold;
            transition: transform 0.3s ease;
        }
        
        .feature-card li:hover::before {
            transform: translateX(4px);
        }
        
        .quick-actions {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 12px;
        }
        
        .quick-action-btn {
            padding: 12px;
            background: rgba(99, 102, 241, 0.1);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            color: var(--text-light);
            font-size: 0.85em;
            cursor: pointer;
            transition: all 0.3s ease;
            text-align: center;
        }
        
        .quick-action-btn:hover {
            background: rgba(99, 102, 241, 0.2);
            border-color: var(--primary-color);
            transform: translateY(-2px);
        }
        
        @media (max-width: 1024px) {
            .main-content {
                grid-template-columns: 1fr;
            }
            
            .sidebar {
                grid-template-columns: repeat(2, 1fr);
            }
        }
        
        @media (max-width: 768px) {
            .header h1 {
                font-size: 1.8em;
            }
            
            .stats-grid {
                grid-template-columns: repeat(2, 1fr);
            }
            
            .message {
                max-width: 90%;
            }
            
            .sidebar {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="header-content">
                <div class="header-left">
                    <h1>E-Ticaret Lojistik AI</h1>
                    <p>Yapay Zeka Destekli Akıllı Sipariş & Kargo Optimizasyon Platformu</p>
                    <span class="header-badge">v2.0 Professional</span>
                </div>
            </div>
        </div>
        
        <div class="main-content">
            <div class="chat-section">
                <div class="chat-header">
                    <div class="status-indicator"></div>
                    <div class="chat-header-text">
                        <h3>AI Asistan Aktif</h3>
                        <p>Sorularınıza anında yanıt vermeye hazır</p>
                    </div>
                </div>
                <div id="chat-box" class="chat-box"></div>
                <div class="input-area">
                    <input type="text" id="user-input" placeholder="Mesajınızı yazın..." onkeypress="handleKeyPress(event)" autocomplete="off">
                    <button id="send-btn" onclick="sendMessage()">Gönder</button>
                </div>
            </div>
            
            <div class="sidebar">
                <div class="stats-grid">
                    <div class="stat-card">
                        <h3>Hesaplamalar</h3>
                        <div class="number" id="calc-count">0</div>
                    </div>
                    <div class="stat-card">
                        <h3>Fiyat Analizi</h3>
                        <div class="number" id="price-count">0</div>
                    </div>
                    <div class="stat-card">
                        <h3>Hatırlatıcılar</h3>
                        <div class="number" id="reminder-count">0</div>
                    </div>
                    <div class="stat-card">
                        <h3>Mesajlar</h3>
                        <div class="number" id="message-count">0</div>
                    </div>
                </div>
                
                <div class="feature-card">
                    <h3>AI Yetenekleri</h3>
                    <ul>
                        <li>Hacimsel Ağırlık Hesaplama</li>
                        <li>Gerçek Zamanlı Fiyat Karşılaştırma</li>
                        <li>Akıllı Sipariş Takibi</li>
                        <li>Kargo Maliyet Optimizasyonu</li>
                        <li>Müşteri Hatırlatıcı Sistemi</li>
                        <li>Lojistik Danışmanlık</li>
                    </ul>
                </div>
                
                <div class="feature-card">
                    <h3>Hızlı Eylemler</h3>
                    <div class="quick-actions">
                        <div class="quick-action-btn" onclick="quickAction('kargo')">Kargo Hesapla</div>
                        <div class="quick-action-btn" onclick="quickAction('fiyat')">Fiyat Ara</div>
                        <div class="quick-action-btn" onclick="quickAction('takip')">Sipariş Takip</div>
                        <div class="quick-action-btn" onclick="quickAction('hacim')">Hacim Hesapla</div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let messageCount = 0;
        let isProcessing = false;
        
        function addMessage(content, isUser) {
            const chatBox = document.getElementById('chat-box');
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message ' + (isUser ? 'user' : 'bot');
            messageDiv.textContent = content;
            
            chatBox.appendChild(messageDiv);
            chatBox.scrollTop = chatBox.scrollHeight;
            
            if (isUser) {
                messageCount++;
                document.getElementById('message-count').textContent = messageCount;
            }
        }
        
        function addLoadingMessage() {
            const chatBox = document.getElementById('chat-box');
            const messageDiv = document.createElement('div');
            messageDiv.className = 'message bot loading';
            messageDiv.id = 'loading-message';
            messageDiv.textContent = 'AI analiz yapıyor...';
            chatBox.appendChild(messageDiv);
            chatBox.scrollTop = chatBox.scrollHeight;
        }
        
        function removeLoadingMessage() {
            const loadingMsg = document.getElementById('loading-message');
            if (loadingMsg) {
                loadingMsg.remove();
            }
        }
        
        async function sendMessage() {
            if (isProcessing) return;
            
            const input = document.getElementById('user-input');
            const sendBtn = document.getElementById('send-btn');
            const message = input.value.trim();
            
            if (!message) return;
            
            isProcessing = true;
            sendBtn.disabled = true;
            sendBtn.textContent = 'Gönderiliyor...';
            
            addMessage(message, true);
            input.value = '';
            addLoadingMessage();
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({message: message})
                });
                
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }
                
                const data = await response.json();
                removeLoadingMessage();
                
                if (data.error) {
                    addMessage('Hata: ' + data.error, false);
                } else {
                    addMessage(data.response, false);
                }
                
                if (data.stats) {
                    document.getElementById('calc-count').textContent = data.stats.calculations || 0;
                    document.getElementById('price-count').textContent = data.stats.price_comparisons || 0;
                    document.getElementById('reminder-count').textContent = data.stats.reminders || 0;
                }
                
            } catch (error) {
                removeLoadingMessage();
                addMessage('Bağlantı hatası: ' + error.message, false);
            } finally {
                isProcessing = false;
                sendBtn.disabled = false;
                sendBtn.textContent = 'Gönder';
            }
        }
        
        function handleKeyPress(event) {
            if (event.key === 'Enter' && !isProcessing) {
                sendMessage();
            }
        }
        
        function quickAction(type) {
            const input = document.getElementById('user-input');
            const actions = {
                'kargo': 'İstanbul Ankara 3 kg kargo maliyeti',
                'fiyat': 'iPhone fiyatlarını karşılaştır',
                'takip': 'SP001 siparişini takip et',
                'hacim': '30x20x15 cm kutu hacimsel ağırlık'
            };
            input.value = actions[type];
            input.focus();
        }
        
        setTimeout(() => {
            addMessage('Merhaba! E-Ticaret Lojistik AI Asistanınıza hoş geldiniz.\\n\\nSize nasıl yardımcı olabilirim?\\n\\n• Kargo maliyet hesaplama\\n• Ürün fiyat karşılaştırma\\n• Sipariş takibi\\n• Hacimsel ağırlık hesaplama\\n\\nHızlı başlamak için sağdaki butonları kullanabilirsiniz.', false);
        }, 1000);
        
        const suggestions = [
            "İstanbul Ankara 3 kg kargo maliyeti",
            "30x25x15 cm kutu hacimsel ağırlık",
            "Laptop fiyatlarını karşılaştır",
            "SP001 siparişini takip et"
        ];
        
        let suggestionIndex = 0;
        const inputField = document.getElementById('user-input');
        
        setInterval(() => {
            if (inputField === document.activeElement || isProcessing) return;
            inputField.placeholder = suggestions[suggestionIndex];
            suggestionIndex = (suggestionIndex + 1) % suggestions.length;
        }, 4000);
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'Geçersiz istek'}), 400
        
        user_message = data['message'].strip()
        if not user_message:
            return jsonify({'error': 'Mesaj boş olamaz'}), 400
        
        bot = get_chatbot()
        response = bot.chat(user_message)
        stats = bot.get_statistics()
        
        return jsonify({
            'response': response,
            'stats': stats,
            'success': True
        })
        
    except Exception as e:
        logger.error(f"Chat endpoint hatası: {e}")
        return jsonify({'error': f'Sunucu hatası: {str(e)}'}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        bot = get_chatbot()
        return jsonify(bot.get_statistics())
    except Exception as e:
        logger.error(f"Stats endpoint hatası: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '2.0'
    })

if __name__ == '__main__':
    print("=" * 60)
    print("E-Ticaret Akıllı Lojistik Chatbot v2.0 Professional")
    print("=" * 60)
    print("Sunucu: http://localhost:5000")
    print("Demo modda çalışıyor")
    print("=" * 60)
    
    try:
        app.run(
            debug=Config.DEBUG,
            host=Config.HOST,
            port=Config.PORT
        )
    except Exception as e:
        logger.error(f"Uygulama başlatılamadı: {e}")