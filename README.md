# 📦 E-Ticaret Akıllı Lojistik Chatbot v2.0

<div align="center">

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask Version](https://img.shields.io/badge/flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

**Yapay Zeka Destekli Akıllı Sipariş & Kargo Optimizasyon Platformu**

[Özellikler](#özellikler) • [Kurulum](#kurulum) • [Kullanım](#kullanım) • [API](#api-endpoints) • [Geliştirme](#geliştirme)

</div>

---

## 📋 İçindekiler

* [Genel Bakış](#genel-bakış)
* [Özellikler](#özellikler)
* [Teknoloji Stack](#teknoloji-stack)
* [Sistem Gereksinimleri](#sistem-gereksinimleri)
* [Kurulum](#kurulum)
* [Yapılandırma](#yapılandırma)
* [Kullanım](#kullanım)
* [API Endpoints](#api-endpoints)
* [Proje Yapısı](#proje-yapısı)
* [Geliştirme](#geliştirme)
* [Test](#test)
* [Deployment](#deployment)
* [Sorun Giderme](#sorun-giderme)
* [Katkıda Bulunma](#katkıda-bulunma)
* [Lisans](#lisans)

---

## 🎯 Genel Bakış

E-Ticaret Akıllı Lojistik Chatbot, e-ticaret şirketlerinin lojistik süreçlerini optimize etmek ve müşteri hizmetlerini geliştirmek için tasarlanmış, yapay zeka destekli bir platformdur.


---

## ✨ Özellikler

### 🚛 Lojistik Optimizasyonu

#### 1. Hacimsel Ağırlık Hesaplama

* 3 farklı kargo hizmet türü desteği (Standard, Express, Priority)
* Gerçek ağırlık vs hacimsel ağırlık karşılaştırması
* Paketleme optimizasyon önerileri

#### 2. Kargo Maliyet Analizi

* 6 şehir arası mesafe hesaplama (İstanbul, Ankara, İzmir, Antalya, Bursa, Adana)
* Hizmet türüne göre fiyatlandırma
* Tahmini teslimat süresi hesaplama

### 💰 Fiyat İstihbaratı

#### Ürün Fiyat Karşılaştırma

* iPhone, Laptop, Ayakkabı, Televizyon
* 4+ e-ticaret sitesi entegrasyonu
* En düşük/yüksek fiyat analizi
* Ortalama fiyat hesaplama
* Tasarruf yüzdesi gösterimi
* Site bazlı stok durumu

### 📦 Sipariş Yönetimi

* Gerçek zamanlı sipariş durumu
* Kargo takip numarası
* Tahmini teslimat tarihi
* Kargo firması bilgisi

### ⏰ Akıllı Hatırlatıcılar

* Terk edilmiş sepet hatırlatıcıları
* Müşteri takip sistemi
* Özelleştirilebilir hatırlatma süreleri
* Veritabanı tabanlı kalıcı kayıt

---

## 🛠 Teknoloji Stack

### Backend

* **Python 3.8+**
* **Flask 3.0.0**
* **SQLite**
* **OpenAI GPT-3.5** 

### Frontend

* **HTML5/CSS3**
* **Vanilla JavaScript**
* **Responsive Design**

### Mimari

* **Modüler Yapı**
* **MVC Pattern**
* **RESTful API**
* **Context Manager**



## 🚀 Kurulum

### 1. Hızlı Kurulum 

```bash
git clone https://github.com/your-username/ecommerce-chatbot.git
cd ecommerce-chatbot
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Tarayıcıdan: [http://localhost:5000](http://localhost:5000)


---

## 📖 Kullanım

### Web Arayüzü

```bash
python app.py
```

Tarayıcıda: `http://localhost:5000`

### Örnek Komutlar

* İstanbul Ankara 3 kg kargo maliyeti
* 30x20x15 cm kutu hesapla
* iPhone fiyatlarını karşılaştır
* SP001 siparişini takip et

### Programatik Kullanım

```python
from chatbot import ECommerceChatbot
bot = ECommerceChatbot()
result = bot.calculate_shipping_cost("istanbul", "ankara", 3.0)
print(result)
```

## 📁 Proje Yapısı

```
ecommerce-chatbot/
├── app.py
├── chatbot.py
├── config.py
├── database.py
├── utils.py
├── requirements.txt
├── .env.example
├── README.md
├── ecommerce_bot.db
└── tests/
    └── test_chatbot.py
```

---


## 🤝 Katkıda Bulunma

* Fork edin
* Branch oluşturun
* Commit & Push yapın
* Pull Request açın

