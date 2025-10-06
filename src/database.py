# database.py
"""
Veritabanı işlemleri modülü
"""
import sqlite3
import logging
from contextlib import contextmanager
from datetime import datetime
from typing import List, Dict, Optional
from config import Config

# Logger ayarları
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Veritabanı yönetim sınıfı"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or Config.DATABASE_PATH
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """Context manager ile veritabanı bağlantısı yönetimi"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Dict-like access
            yield conn
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Veritabanı hatası: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def init_database(self):
        """Veritabanı tablolarını oluşturur"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Terk edilmiş sepetler tablosu
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS abandoned_carts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        customer_id TEXT NOT NULL,
                        product_name TEXT NOT NULL,
                        quantity INTEGER NOT NULL,
                        price REAL NOT NULL,
                        abandoned_at TEXT NOT NULL,
                        reminded BOOLEAN DEFAULT 0,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Siparişler tablosu
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS orders (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        order_id TEXT UNIQUE NOT NULL,
                        customer_id TEXT NOT NULL,
                        status TEXT NOT NULL,
                        estimated_delivery TEXT,
                        tracking_number TEXT,
                        total_amount REAL,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Hatırlatıcılar tablosu
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS reminders (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT,
                        remind_at TEXT NOT NULL,
                        completed BOOLEAN DEFAULT 0,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                        completed_at TEXT
                    )
                ''')
                
                # Hesaplamalar tablosu
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS calculations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        calculation_type TEXT NOT NULL,
                        input_data TEXT NOT NULL,
                        result_data TEXT NOT NULL,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Fiyat karşılaştırmaları tablosu
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS price_comparisons (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        product_name TEXT NOT NULL,
                        comparison_data TEXT NOT NULL,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                logger.info("Veritabanı başarıyla başlatıldı")
                
        except Exception as e:
            logger.error(f"Veritabanı başlatma hatası: {e}")
            raise
    
    def save_abandoned_cart(self, customer_id: str, product_name: str, 
                           quantity: int, price: float) -> bool:
        """Terk edilmiş sepet kaydeder"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO abandoned_carts 
                    (customer_id, product_name, quantity, price, abandoned_at)
                    VALUES (?, ?, ?, ?, ?)
                ''', (customer_id, product_name, quantity, price, 
                     datetime.now().isoformat()))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Sepet kaydetme hatası: {e}")
            return False
    
    def save_reminder(self, title: str, description: str, remind_at: str) -> Optional[int]:
        """Hatırlatıcı kaydeder ve ID döner"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO reminders (title, description, remind_at)
                    VALUES (?, ?, ?)
                ''', (title, description, remind_at))
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Hatırlatıcı kaydetme hatası: {e}")
            return None
    
    def save_calculation(self, calc_type: str, input_data: str, result_data: str) -> bool:
        """Hesaplama kaydeder"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO calculations (calculation_type, input_data, result_data)
                    VALUES (?, ?, ?)
                ''', (calc_type, input_data, result_data))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Hesaplama kaydetme hatası: {e}")
            return False
    
    def save_price_comparison(self, product_name: str, comparison_data: str) -> bool:
        """Fiyat karşılaştırması kaydeder"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO price_comparisons (product_name, comparison_data)
                    VALUES (?, ?)
                ''', (product_name, comparison_data))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Fiyat karşılaştırması kaydetme hatası: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, int]:
        """İstatistikleri getirir"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                stats = {}
                
                # Hesaplama sayısı
                cursor.execute("SELECT COUNT(*) FROM calculations")
                stats['calculations'] = cursor.fetchone()[0]
                
                # Fiyat karşılaştırması sayısı
                cursor.execute("SELECT COUNT(*) FROM price_comparisons")
                stats['price_comparisons'] = cursor.fetchone()[0]
                
                # Hatırlatıcı sayısı
                cursor.execute("SELECT COUNT(*) FROM reminders")
                stats['reminders'] = cursor.fetchone()[0]
                
                # Terk edilmiş sepet sayısı
                cursor.execute("SELECT COUNT(*) FROM abandoned_carts")
                stats['abandoned_carts'] = cursor.fetchone()[0]
                
                return stats
                
        except Exception as e:
            logger.error(f"İstatistik alma hatası: {e}")
            return {'calculations': 0, 'price_comparisons': 0, 'reminders': 0, 'abandoned_carts': 0}