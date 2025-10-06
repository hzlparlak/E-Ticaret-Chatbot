# utils.py
"""
Yardımcı fonksiyonlar modülü
"""
import re
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from config import Config

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    """Doğrulama hatası"""
    pass

class CalculationUtils:
    """Hesaplama yardımcı fonksiyonları"""
    
    @staticmethod
    def validate_dimensions(length: float, width: float, height: float) -> bool:
        """Boyut değerlerini doğrular"""
        if any(dim <= 0 for dim in [length, width, height]):
            raise ValidationError("Boyut değerleri sıfırdan büyük olmalıdır")
        if any(dim > 1000 for dim in [length, width, height]):
            raise ValidationError("Boyut değerleri 1000 cm'den küçük olmalıdır")
        return True
    
    @staticmethod
    def validate_weight(weight: float) -> bool:
        """Ağırlık değerini doğrular"""
        if weight <= 0:
            raise ValidationError("Ağırlık sıfırdan büyük olmalıdır")
        if weight > 1000:
            raise ValidationError("Ağırlık 1000 kg'dan küçük olmalıdır")
        return True
    
    @staticmethod
    def calculate_volumetric_weight(length: float, width: float, height: float, 
                                  service_type: str = "standard") -> Dict:
        """Hacimsel ağırlık hesaplar"""
        try:
            # Doğrulama
            CalculationUtils.validate_dimensions(length, width, height)
            
            # Hacimsel ağırlık hesaplama
            volume_cm3 = length * width * height
            divisor = Config.CARGO_CONFIG["volumetric_divisors"].get(service_type, 5000)
            volumetric_weight = volume_cm3 / divisor
            
            # Maliyet hesaplama
            cost_per_kg = Config.CARGO_CONFIG["cost_per_kg"]
            estimated_cost = volumetric_weight * cost_per_kg
            
            result = {
                "dimensions": f"{length}x{width}x{height} cm",
                "volume_cm3": volume_cm3,
                "volumetric_weight_kg": round(volumetric_weight, 2),
                "divisor": divisor,
                "service_type": service_type,
                "estimated_cost_tl": round(estimated_cost, 2),
                "calculation_time": datetime.now().isoformat()
            }
            
            return result
            
        except ValidationError as e:
            logger.warning(f"Boyut doğrulama hatası: {e}")
            return {"error": str(e)}
        except Exception as e:
            logger.error(f"Hacimsel ağırlık hesaplama hatası: {e}")
            return {"error": f"Hesaplama hatası: {str(e)}"}
    
    @staticmethod
    def calculate_shipping_cost(origin: str, destination: str, weight: float, 
                              service_type: str = "standard") -> Dict:
        """Kargo maliyeti hesaplar"""
        try:
            # Doğrulama
            CalculationUtils.validate_weight(weight)
            
            # Şehir isimlerini normalize et
            origin_clean = origin.lower().strip()
            destination_clean = destination.lower().strip()
            
            # Mesafe bul
            distance = CalculationUtils._get_distance(origin_clean, destination_clean)
            if distance is None:
                return {"error": f"'{origin}' ve '{destination}' arasındaki mesafe bulunamadı"}
            
            # Maliyet hesaplama
            base_rates = Config.CARGO_CONFIG["base_rates"]
            rate = base_rates.get(service_type, base_rates["standard"])
            
            base_cost = weight * rate
            distance_factor = Config.CARGO_CONFIG["distance_multiplier_factor"]
            distance_multiplier = 1 + (distance / distance_factor)
            total_cost = base_cost * distance_multiplier
            
            # Teslimat süresi hesaplama
            delivery_days = CalculationUtils._calculate_delivery_days(distance, service_type)
            
            result = {
                "origin": origin.title(),
                "destination": destination.title(),
                "weight_kg": weight,
                "service_type": service_type,
                "distance_km": distance,
                "base_cost_tl": round(base_cost, 2),
                "total_cost_tl": round(total_cost, 2),
                "estimated_delivery_days": delivery_days,
                "calculation_time": datetime.now().isoformat()
            }
            
            return result
            
        except ValidationError as e:
            logger.warning(f"Kargo hesaplama doğrulama hatası: {e}")
            return {"error": str(e)}
        except Exception as e:
            logger.error(f"Kargo maliyeti hesaplama hatası: {e}")
            return {"error": f"Hesaplama hatası: {str(e)}"}
    
    @staticmethod
    def _get_distance(origin: str, destination: str) -> Optional[int]:
        """İki şehir arasındaki mesafeyi döner"""
        city_distances = Config.CITY_DISTANCES
        
        # Direkt arama
        distance = city_distances.get((origin, destination))
        if distance:
            return distance
        
        # Ters arama
        distance = city_distances.get((destination, origin))
        if distance:
            return distance
        
        # Varsayılan mesafe
        return 500
    
    @staticmethod
    def _calculate_delivery_days(distance: int, service_type: str) -> int:
        """Teslimat süresini hesaplar"""
        base_days = {
            "standard": 3,
            "express": 1,
            "priority": 1
        }
        
        base = base_days.get(service_type, 3)
        
        if service_type == "standard":
            return base + (distance // 300)
        elif service_type == "express":
            return base + (distance // 500)
        else:  # priority
            return base

class PriceComparison:
    """Fiyat karşılaştırma yardımcı sınıfı"""
    
    @staticmethod
    def search_product_prices(product_name: str, max_results: int = 3) -> Dict:
        """Ürün fiyatlarını arar ve karşılaştırır"""
        try:
            # Ürün adını normalize et
            product_key = PriceComparison._normalize_product_name(product_name)
            
            if not product_key:
                return {
                    "product": product_name,
                    "error": f"'{product_name}' için fiyat bulunamadı",
                    "available_products": list(Config.DEMO_PRICES.keys()),
                    "suggestion": "Desteklenen ürünlerden birini deneyin"
                }
            
            prices = Config.DEMO_PRICES[product_key][:max_results]
            
            # Fiyat analizi
            analysis = PriceComparison._analyze_prices(prices)
            
            result = {
                "product": product_name,
                "found_results": len(prices),
                "prices": prices,
                "analysis": analysis,
                "search_time": datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Fiyat arama hatası: {e}")
            return {"error": f"Fiyat arama hatası: {str(e)}"}
    
    @staticmethod
    def _normalize_product_name(product_name: str) -> Optional[str]:
        """Ürün adını normalize eder"""
        product_lower = product_name.lower()
        
        for key in Config.DEMO_PRICES.keys():
            if key in product_lower or product_lower in key:
                return key
        
        # Alternatif aramalar
        alternatives = {
            "telefon": "iphone",
            "bilgisayar": "laptop",
            "notebook": "laptop",
            "ayakkabi": "ayakkabı",
            "tv": "televizyon"
        }
        
        for alt, main in alternatives.items():
            if alt in product_lower:
                return main
        
        return None
    
    @staticmethod
    def _analyze_prices(prices: List[Dict]) -> Dict:
        """Fiyat listesini analiz eder"""
        if not prices:
            return {}
        
        min_price = min(prices, key=lambda x: x["price"])
        max_price = max(prices, key=lambda x: x["price"])
        avg_price = sum(p["price"] for p in prices) / len(prices)
        
        price_difference = max_price["price"] - min_price["price"]
        savings_percentage = round((price_difference / max_price["price"]) * 100, 1)
        
        return {
            "lowest_price": min_price,
            "highest_price": max_price,
            "average_price": round(avg_price, 2),
            "price_difference": price_difference,
            "savings_percentage": savings_percentage,
            "recommendation": f"{min_price['site']} en uygun fiyat sunuyor"
        }

class TextUtils:
    """Metin işleme yardımcı fonksiyonları"""
    
    @staticmethod
    def extract_numbers(text: str) -> List[float]:
        """Metinden sayıları çıkarır"""
        numbers = re.findall(r'\d+\.?\d*', text)
        return [float(num) for num in numbers]
    
    @staticmethod
    def extract_cities(text: str) -> List[str]:
        """Metinden şehir adlarını çıkarır"""
        cities = ['istanbul', 'ankara', 'izmir', 'antalya', 'bursa', 'adana']
        found_cities = []
        
        text_lower = text.lower()
        for city in cities:
            if city in text_lower:
                found_cities.append(city)
        
        return found_cities
    
    @staticmethod
    def format_currency(amount: float, currency: str = "TL") -> str:
        """Para formatlar"""
        return f"{amount:,.2f} {currency}"
    
    @staticmethod
    def format_response(template: str, **kwargs) -> str:
        """Yanıt şablonunu formatlar"""
        try:
            return template.format(**kwargs)
        except KeyError as e:
            logger.error(f"Template formatıyla hatası: {e}")
            return f"Yanıt formatıyla hatası: {e}"