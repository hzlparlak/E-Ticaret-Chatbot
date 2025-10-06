# chatbot.py
"""
Chatbot ana sınıfı ve logic modülü
"""
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from openai import OpenAI

from config import Config
from database import DatabaseManager
from utils import CalculationUtils, PriceComparison, TextUtils, ValidationError

logger = logging.getLogger(__name__)

class ChatbotError(Exception):
    """Chatbot özel hatası"""
    pass

class ECommerceChatbot:
    """E-Ticaret Akıllı Lojistik Asistanı"""
    
    def __init__(self):
        self.config = Config()
        self.db = DatabaseManager()
        self.openai_client = self._initialize_openai_client()
        self.conversation_history = []
        self._initialize_system_message()
        
        logger.info("ECommerceChatbot başlatıldı")
    
    def _initialize_openai_client(self) -> Optional[OpenAI]:
        """OpenAI client'ını başlatır"""
        if self.config.OPENAI_API_KEY:
            try:
                return OpenAI(api_key=self.config.OPENAI_API_KEY)
            except Exception as e:
                logger.error(f"OpenAI client başlatma hatası: {e}")
                return None
        else:
            logger.warning("OpenAI API key bulunamadı - demo modda çalışacak")
            return None
    
    def _initialize_system_message(self):
        """Sistem mesajını başlatır"""
        system_message = {
            "role": "system",
            "content": """Sen gelişmiş bir E-Ticaret Akıllı Sipariş ve Lojistik Asistanı chatbot'usun. 
            Lojistik optimizasyonu, fiyat karşılaştırma, müşteri takibi ve sipariş yönetimi konularında uzmansın.
            Kargo maliyetlerini hesaplayabilir, fiyat araştırması yapabilir ve müşteri hatırlatıcıları oluşturabilirsin.
            
            Kullanıcılara karşı dostça, profesyonel ve yardımcı olmalısın.
            Teknik terimlerini açıklarken anlaşılır dil kullan.
            Hesaplama sonuçlarını düzenli ve okunabilir formatta sun."""
        }
        self.conversation_history.append(system_message)
    
    def chat(self, user_message: str) -> str:
        """Ana chat fonksiyonu"""
        try:
            self.conversation_history.append({"role": "user", "content": user_message})
            
            if self.openai_client:
                return self._handle_openai_chat(user_message)
            else:
                return self._handle_demo_chat(user_message)
                
        except Exception as e:
            logger.error(f"Chat işleme hatası: {e}")
            return f"Üzgünüm, bir hata oluştu: {str(e)}"
    
    def _handle_openai_chat(self, user_message: str) -> str:
        """OpenAI ile chat işlemi"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=self.conversation_history,
                functions=self._get_function_definitions(),
                function_call="auto",
                temperature=0.7,
                max_tokens=1000
            )
            
            message = response.choices[0].message
            
            if message.function_call:
                return self._handle_function_call(message)
            else:
                answer = message.content
                self.conversation_history.append({"role": "assistant", "content": answer})
                return answer
                
        except Exception as e:
            logger.error(f"OpenAI chat hatası: {e}")
            return f"AI servis hatası: {str(e)}"
    
    def _handle_function_call(self, message) -> str:
        """Fonksiyon çağrısını işler"""
        try:
            function_name = message.function_call.name
            function_args = json.loads(message.function_call.arguments)
            
            # Fonksiyon haritası
            function_map = {
                "calculate_volumetric_weight": self.calculate_volumetric_weight,
                "calculate_shipping_cost": self.calculate_shipping_cost,
                "search_product_prices": self.search_product_prices,
                "track_order": self.track_order,
                "create_reminder": self.create_reminder,
                "create_abandoned_cart_reminder": self.create_abandoned_cart_reminder
            }
            
            if function_name not in function_map:
                return f"Bilinmeyen fonksiyon: {function_name}"
            
            # Fonksiyonu çağır
            result = function_map[function_name](**function_args)
            
            # Conversation history'ye ekle
            self.conversation_history.append({
                "role": "assistant",
                "content": None,
                "function_call": message.function_call
            })
            
            self.conversation_history.append({
                "role": "function",
                "name": function_name,
                "content": json.dumps(result, ensure_ascii=False)
            })
            
            # Final yanıt al
            final_response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=self.conversation_history,
                temperature=0.7
            )
            
            final_answer = final_response.choices[0].message.content
            self.conversation_history.append({"role": "assistant", "content": final_answer})
            
            return final_answer
            
        except Exception as e:
            logger.error(f"Fonksiyon çağrı hatası: {e}")
            return f"Fonksiyon işleme hatası: {str(e)}"
    
    def _handle_demo_chat(self, user_message: str) -> str:
        """Demo mode chat işlemi"""
        message_lower = user_message.lower()
        
        try:
            # Kargo maliyet hesaplama
            if any(word in message_lower for word in ['kargo', 'maliyet', 'gönder', 'teslimat']):
                cities = TextUtils.extract_cities(user_message)
                if len(cities) >= 2:
                    numbers = TextUtils.extract_numbers(user_message)
                    weight = numbers[0] if numbers else 3.0
                    
                    result = self.calculate_shipping_cost(cities[0], cities[1], weight)
                    return self._format_shipping_response(result)
            
            # Hacimsel ağırlık hesaplama
            elif any(word in message_lower for word in ['hacim', 'cm', 'kutu', 'boyut', 'hesapla']):
                numbers = TextUtils.extract_numbers(user_message)
                if len(numbers) >= 3:
                    result = self.calculate_volumetric_weight(numbers[0], numbers[1], numbers[2])
                    return self._format_volumetric_response(result)
            
            # Fiyat karşılaştırma
            elif any(word in message_lower for word in ['fiyat', 'karşılaştır']):
                for product in self.config.DEMO_PRICES.keys():
                    if product in message_lower:
                        result = self.search_product_prices(product)
                        return self._format_price_response(result)
            
            # Sipariş takibi
            elif any(word in message_lower for word in ['takip', 'sipariş', 'sp']):
                for order_id in self.config.DEMO_ORDERS.keys():
                    if order_id.lower() in message_lower:
                        result = self.track_order(order_id)
                        return self._format_order_response(result)
            
            # Hatırlatıcı
            elif any(word in message_lower for word in ['hatırlatıcı', 'hatırlat', 'sepet']):
                result = self.create_reminder("Sepet Hatırlatıcısı", 
                                            "Müşteri sepet kontrolü", 30)
                return self._format_reminder_response(result)
            
            # Varsayılan yanıt
            return self._get_default_demo_response()
            
        except Exception as e:
            logger.error(f"Demo chat hatası: {e}")
            return f"İşlem sırasında hata oluştu: {str(e)}"
    
    def calculate_volumetric_weight(self, length: float, width: float, height: float,
                                  actual_weight: Optional[float] = None,
                                  service_type: str = "standard") -> Dict:
        """Hacimsel ağırlık hesaplar"""
        try:
            result = CalculationUtils.calculate_volumetric_weight(
                length, width, height, service_type
            )
            
            if "error" not in result:
                # Gerçek ağırlık karşılaştırması
                if actual_weight:
                    result["actual_weight_kg"] = actual_weight
                    result["billable_weight_kg"] = max(
                        result["volumetric_weight_kg"], actual_weight
                    )
                    result["optimization_tip"] = (
                        "Hacimsel ağırlık daha yüksek - paketleme optimize edilebilir"
                        if result["volumetric_weight_kg"] > actual_weight
                        else "Optimum paketleme"
                    )
                
                # Veritabanına kaydet
                self.db.save_calculation(
                    "volumetric_weight",
                    json.dumps({"length": length, "width": width, "height": height}),
                    json.dumps(result)
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Hacimsel ağırlık hesaplama hatası: {e}")
            return {"error": str(e)}
    
    def calculate_shipping_cost(self, origin: str, destination: str, weight: float,
                              service_type: str = "standard") -> Dict:
        """Kargo maliyeti hesaplar"""
        try:
            result = CalculationUtils.calculate_shipping_cost(
                origin, destination, weight, service_type
            )
            
            if "error" not in result:
                # Veritabanına kaydet
                self.db.save_calculation(
                    "shipping_cost",
                    json.dumps({
                        "origin": origin, "destination": destination,
                        "weight": weight, "service_type": service_type
                    }),
                    json.dumps(result)
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Kargo maliyet hesaplama hatası: {e}")
            return {"error": str(e)}
    
    def search_product_prices(self, product_name: str, max_results: int = 4) -> Dict:
        """Ürün fiyatlarını arar"""
        try:
            result = PriceComparison.search_product_prices(product_name, max_results)
            
            if "error" not in result and "found_results" in result:
                # Veritabanına kaydet
                self.db.save_price_comparison(
                    product_name,
                    json.dumps(result)
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Fiyat arama hatası: {e}")
            return {"error": str(e)}
    
    def track_order(self, order_id: str) -> Dict:
        """Sipariş takibi"""
        try:
            if order_id.upper() in self.config.DEMO_ORDERS:
                return {
                    "found": True,
                    "order": self.config.DEMO_ORDERS[order_id.upper()],
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "found": False,
                    "message": f"Sipariş {order_id} bulunamadı",
                    "available_orders": list(self.config.DEMO_ORDERS.keys())
                }
                
        except Exception as e:
            logger.error(f"Sipariş takip hatası: {e}")
            return {"error": str(e)}
    
    def create_reminder(self, title: str, description: str, 
                       remind_in_minutes: int = 60) -> Dict:
        """Hatırlatıcı oluşturur"""
        try:
            remind_at = datetime.now() + timedelta(minutes=remind_in_minutes)
            
            # Veritabanına kaydet
            reminder_id = self.db.save_reminder(
                title, description, remind_at.isoformat()
            )
            
            if reminder_id:
                return {
                    "success": True,
                    "reminder_id": reminder_id,
                    "title": title,
                    "description": description,
                    "remind_at": remind_at.isoformat(),
                    "remind_in_minutes": remind_in_minutes
                }
            else:
                return {"error": "Hatırlatıcı kaydedilemedi"}
                
        except Exception as e:
            logger.error(f"Hatırlatıcı oluşturma hatası: {e}")
            return {"error": str(e)}
    
    def create_abandoned_cart_reminder(self, customer_id: str, product_name: str,
                                     quantity: int, price: float) -> Dict:
        """Terk edilmiş sepet hatırlatıcısı"""
        try:
            success = self.db.save_abandoned_cart(customer_id, product_name, quantity, price)
            
            if success:
                return {
                    "success": True,
                    "customer_id": customer_id,
                    "product": product_name,
                    "quantity": quantity,
                    "total_value": price * quantity,
                    "message": "Sepet hatırlatıcısı kaydedildi"
                }
            else:
                return {"error": "Sepet hatırlatıcısı kaydedilemedi"}
                
        except Exception as e:
            logger.error(f"Sepet hatırlatıcısı hatası: {e}")
            return {"error": str(e)}
    
    def get_statistics(self) -> Dict:
        """İstatistikleri getirir"""
        return self.db.get_statistics()
    
    def _format_shipping_response(self, result: Dict) -> str:
        """Kargo yanıtını formatlar"""
        if "error" in result:
            return f"❌ Kargo hesaplama hatası: {result['error']}"
        
        return f"""🚛 Kargo Maliyeti Hesaplama

📍 Güzergah: {result['origin']} → {result['destination']}
📏 Mesafe: {result['distance_km']} km
⚖️ Ağırlık: {result['weight_kg']} kg
🚚 Hizmet Türü: {result['service_type'].title()}

💰 Temel Maliyet: {TextUtils.format_currency(result['base_cost_tl'])}
💰 Toplam Maliyet: {TextUtils.format_currency(result['total_cost_tl'])}
📅 Tahmini Teslimat: {result['estimated_delivery_days']} gün

⏰ Hesaplama Zamanı: {result['calculation_time'][:19]}"""
    
    def _format_volumetric_response(self, result: Dict) -> str:
        """Hacimsel ağırlık yanıtını formatlar"""
        if "error" in result:
            return f"❌ Hacimsel ağırlık hatası: {result['error']}"
        
        response = f"""📦 Hacimsel Ağırlık Hesaplama

📏 Boyutlar: {result['dimensions']}
📊 Hacim: {result['volume_cm3']:,} cm³
⚖️ Hacimsel Ağırlık: {result['volumetric_weight_kg']} kg
🔢 Bölen: {result['divisor']} ({result['service_type']})
💰 Tahmini Maliyet: {TextUtils.format_currency(result['estimated_cost_tl'])}"""
        
        if "optimization_tip" in result:
            response += f"\n💡 Öneri: {result['optimization_tip']}"
        
        return response
    
    def _format_price_response(self, result: Dict) -> str:
        """Fiyat karşılaştırma yanıtını formatlar"""
        if "error" in result:
            return f"❌ Fiyat arama hatası: {result['error']}"
        
        if "found_results" not in result:
            return result.get('message', 'Fiyat bulunamadı')
        
        response = f"💰 {result['product']} Fiyat Karşılaştırması\n\n"
        
        for price in result['prices']:
            response += f"🛒 {price['site']}: {TextUtils.format_currency(price['price'])} ({price['availability']})\n"
        
        analysis = result['analysis']
        response += f"\n📊 Analiz:\n"
        response += f"💡 En Ucuz: {analysis['lowest_price']['site']} - {TextUtils.format_currency(analysis['lowest_price']['price'])}\n"
        response += f"💸 En Pahalı: {analysis['highest_price']['site']} - {TextUtils.format_currency(analysis['highest_price']['price'])}\n"
        response += f"📈 Ortalama: {TextUtils.format_currency(analysis['average_price'])}\n"
        response += f"💾 Tasarruf: %{analysis['savings_percentage']} ({TextUtils.format_currency(analysis['price_difference'])})"
        
        return response
    
    def _format_order_response(self, result: Dict) -> str:
        """Sipariş takip yanıtını formatlar"""
        if not result['found']:
            return f"❌ {result['message']}\nMevcut siparişler: {', '.join(result['available_orders'])}"
        
        order = result['order']
        response = f"""📋 Sipariş Takibi - {order['order_id']}

👤 Müşteri: {order['customer_id']}
📊 Durum: {order['status']}
🚛 Kargo Şirketi: {order['shipping_info']['carrier']}
📍 Mevcut Konum: {order['shipping_info']['current_location']}
📅 Tahmini Teslimat: {order['estimated_delivery']}"""
        
        if order['tracking_number']:
            response += f"\n🔍 Takip No: {order['tracking_number']}"
        
        response += f"\n🔄 Son Güncelleme: {order['shipping_info']['last_update']}"
        
        return response
    
    def _format_reminder_response(self, result: Dict) -> str:
        """Hatırlatıcı yanıtını formatlar"""
        if "error" in result:
            return f"❌ Hatırlatıcı hatası: {result['error']}"
        
        return f"""⏰ Hatırlatıcı Oluşturuldu!

📝 Başlık: {result['title']}
📄 Açıklama: {result['description']}
🕐 Hatırlatma: {result['remind_in_minutes']} dakika sonra
🆔 ID: {result['reminder_id']}"""
    
    def _get_default_demo_response(self) -> str:
        """Varsayılan demo yanıtı"""
        return """🤖 Merhaba! Size nasıl yardımcı olabilirim?

💡 Deneyebileceğiniz komutlar:
- 'İstanbul Ankara 5 kg kargo maliyeti'
- '30x20x15 cm kutu hesapla'
- 'iPhone fiyatlarını karşılaştır'
- 'SP001 siparişini takip et'
- 'Hatırlatıcı oluştur'

⚠️ Not: Demo modda çalışıyorum. OpenAI API key ekleyerek tam özellikli kullanım sağlayabilirsiniz."""
    
    def _get_function_definitions(self) -> List[Dict]:
        """OpenAI fonksiyon tanımlarını döner"""
        return [
            {
                "name": "calculate_volumetric_weight",
                "description": "Kargo kutusu için hacimsel ağırlık ve maliyet hesaplar",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "length": {"type": "number", "description": "Uzunluk (cm)"},
                        "width": {"type": "number", "description": "Genişlik (cm)"},
                        "height": {"type": "number", "description": "Yükseklik (cm)"},
                        "actual_weight": {"type": "number", "description": "Gerçek ağırlık (kg) - opsiyonel"},
                        "service_type": {"type": "string", "enum": ["standard", "express", "priority"], "description": "Hizmet türü"}
                    },
                    "required": ["length", "width", "height"]
                }
            },
            {
                "name": "calculate_shipping_cost",
                "description": "Şehirler arası kargo maliyeti hesaplar",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "origin": {"type": "string", "description": "Gönderen şehir"},
                        "destination": {"type": "string", "description": "Alıcı şehir"},
                        "weight": {"type": "number", "description": "Ağırlık (kg)"},
                        "service_type": {"type": "string", "enum": ["standard", "express", "priority"], "description": "Kargo hizmet türü"}
                    },
                    "required": ["origin", "destination", "weight"]
                }
            },
            {
                "name": "search_product_prices",
                "description": "Ürün fiyatlarını farklı sitelerden karşılaştırır",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_name": {"type": "string", "description": "Aranacak ürün adı"},
                        "max_results": {"type": "integer", "description": "Maksimum sonuç sayısı"}
                    },
                    "required": ["product_name"]
                }
            },
            {
                "name": "track_order",
                "description": "Sipariş durumunu takip eder",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "order_id": {"type": "string", "description": "Sipariş numarası"}
                    },
                    "required": ["order_id"]
                }
            },
            {
                "name": "create_reminder",
                "description": "Hatırlatıcı oluşturur",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "Hatırlatıcı başlığı"},
                        "description": {"type": "string", "description": "Hatırlatıcı açıklaması"},
                        "remind_in_minutes": {"type": "integer", "description": "Kaç dakika sonra hatırlatılsın"}
                    },
                    "required": ["title", "description"]
                }
            },
            {
                "name": "create_abandoned_cart_reminder",
                "description": "Terk edilmiş sepet için hatırlatıcı oluşturur",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "customer_id": {"type": "string", "description": "Müşteri ID"},
                        "product_name": {"type": "string", "description": "Ürün adı"},
                        "quantity": {"type": "integer", "description": "Miktar"},
                        "price": {"type": "number", "description": "Birim fiyat"}
                    },
                    "required": ["customer_id", "product_name", "quantity", "price"]
                }
            }
        ]