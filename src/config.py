# config.py
"""
Yapılandırma ayarları
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Uygulama yapılandırma sınıfı"""
    
    # API Ayarları
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # Flask Ayarları
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    DEBUG = os.getenv("FLASK_DEBUG", "True").lower() == "true"
    HOST = os.getenv("FLASK_HOST", "0.0.0.0")
    PORT = int(os.getenv("FLASK_PORT", 5000))
    
    # Veritabanı Ayarları
    DATABASE_PATH = os.getenv("DATABASE_PATH", "ecommerce_bot.db")
    
    # Kargo Hesaplama Ayarları
    CARGO_CONFIG = {
        "volumetric_divisors": {
            "standard": 5000,
            "express": 4000,
            "priority": 3000
        },
        "base_rates": {
            "standard": 8.50,
            "express": 15.00,
            "priority": 25.00
        },
        "cost_per_kg": 12.50,
        "distance_multiplier_factor": 1000
    }
    
    # Şehir Mesafeleri (km)
    CITY_DISTANCES = {
        ("istanbul", "ankara"): 450,
        ("istanbul", "izmir"): 560,
        ("istanbul", "antalya"): 720,
        ("istanbul", "bursa"): 240,
        ("istanbul", "adana"): 940,
        ("ankara", "izmir"): 580,
        ("ankara", "antalya"): 550,
        ("ankara", "bursa"): 350,
        ("ankara", "adana"): 460,
        ("izmir", "antalya"): 420,
        ("izmir", "bursa"): 380,
        ("izmir", "adana"): 680,
        ("bursa", "antalya"): 650,
        ("bursa", "adana"): 850,
        ("antalya", "adana"): 520
    }
    
    # Demo Ürün Fiyatları
    DEMO_PRICES = {
        "iphone": [
            {"site": "Trendyol", "price": 45999, "currency": "TL", "availability": "Stokta", "link": "trendyol.com/iphone"},
            {"site": "Hepsiburada", "price": 46500, "currency": "TL", "availability": "Stokta", "link": "hepsiburada.com/iphone"},
            {"site": "N11", "price": 45750, "currency": "TL", "availability": "2 adet kaldı", "link": "n11.com/iphone"},
            {"site": "GittiGidiyor", "price": 45850, "currency": "TL", "availability": "Stokta", "link": "gittigidiyor.com/iphone"}
        ],
        "laptop": [
            {"site": "Trendyol", "price": 15999, "currency": "TL", "availability": "Stokta", "link": "trendyol.com/laptop"},
            {"site": "Hepsiburada", "price": 16200, "currency": "TL", "availability": "Stokta", "link": "hepsiburada.com/laptop"},
            {"site": "Vatan", "price": 15850, "currency": "TL", "availability": "Mağazada", "link": "vatanbilgisayar.com/laptop"},
            {"site": "Media Markt", "price": 16050, "currency": "TL", "availability": "Online", "link": "mediamarkt.com.tr/laptop"}
        ],
        "ayakkabı": [
            {"site": "Trendyol", "price": 299, "currency": "TL", "availability": "Stokta", "link": "trendyol.com/ayakkabi"},
            {"site": "Hepsiburada", "price": 320, "currency": "TL", "availability": "Stokta", "link": "hepsiburada.com/ayakkabi"},
            {"site": "Morhipo", "price": 285, "currency": "TL", "availability": "Son 3 ürün", "link": "morhipo.com/ayakkabi"},
            {"site": "FLO", "price": 310, "currency": "TL", "availability": "Stokta", "link": "flo.com.tr/ayakkabi"}
        ],
        "televizyon": [
            {"site": "Trendyol", "price": 12999, "currency": "TL", "availability": "Stokta", "link": "trendyol.com/tv"},
            {"site": "Hepsiburada", "price": 13200, "currency": "TL", "availability": "Stokta", "link": "hepsiburada.com/tv"},
            {"site": "Vatan", "price": 12800, "currency": "TL", "availability": "Mağazada", "link": "vatanbilgisayar.com/tv"},
            {"site": "BİM", "price": 12500, "currency": "TL", "availability": "Sınırlı stok", "link": "bim.com.tr/tv"}
        ]
    }
    
    # Demo Sipariş Verileri
    DEMO_ORDERS = {
        "SP001": {
            "order_id": "SP001",
            "customer_id": "CUST123",
            "status": "Kargoya Verildi",
            "tracking_number": "1234567890",
            "estimated_delivery": "2025-09-30",
            "items": [{"name": "iPhone 15", "quantity": 1, "price": 45999}],
            "shipping_info": {
                "carrier": "MNG Kargo",
                "current_location": "Ankara Transit",
                "last_update": "2025-09-28 10:30"
            }
        },
        "SP002": {
            "order_id": "SP002",
            "customer_id": "CUST456",
            "status": "Hazırlanıyor",
            "tracking_number": None,
            "estimated_delivery": "2025-10-02",
            "items": [{"name": "Laptop", "quantity": 1, "price": 15999}],
            "shipping_info": {
                "carrier": "Henüz atanmadı",
                "current_location": "Depo",
                "last_update": "2025-09-28 09:15"
            }
        },
        "SP003": {
            "order_id": "SP003",
            "customer_id": "CUST789",
            "status": "Teslim Edildi",
            "tracking_number": "9876543210",
            "estimated_delivery": "2025-09-27",
            "items": [{"name": "Televizyon", "quantity": 1, "price": 12999}],
            "shipping_info": {
                "carrier": "PTT Kargo",
                "current_location": "Teslim Edildi",
                "last_update": "2025-09-27 14:20"
            }
        }
    }