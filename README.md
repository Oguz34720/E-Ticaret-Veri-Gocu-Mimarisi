# Enterprise E-Commerce Integration & ESB Architecture (PoC)

Bu proje, karmaşık B2B/B2C e-ticaret operasyonlarında (Shopify) ve ERP (Mikro) ekosistemlerinde yaşanan entegrasyon krizlerini çözmek amacıyla tasarlanmış kavramsal bir Kurumsal Hizmet Veriyolu (ESB) mimarisidir.

## 🎯 Projenin Amacı ve Çözülen Darboğazlar
Sistemlerin birbiriyle iletişiminde sıkça karşılaşılan veri kaybı, kilitlenme ve limit sorunlarına karşı özel mimari yaklaşımlar geliştirilmiştir:

*   **Varyasyon ve Mimari Limitlerin Aşılması:** Shopify'ın standart ürün limitlerine takılan karmaşık/çok boyutlu B2B ürün verilerinin, veri bütünlüğü bozulmadan sisteme işlenmesi.
*   **ERP Veri Kalkanı (Type Safety):** Farklı kaynaklardan gelen verilerin ERP sistemlerini kilitlemesini önleyen, işlem öncesi tip güvenliği kontrolü.
*   **Sıfır Kesinti (Zero-Downtime) Operasyonu:** Sistemler arası geçişte veya yoğun kampanya anlarında satışları durdurmadan çalışan asenkron işlem kuyrukları.
*   **Ödeme Mutabakat Güvenliği:** Yerel ödeme geçitleri için uçtan uca doğrulanmış (HMAC) sipariş eşleştirme algoritmaları.

## ⚙️ Test Ortamını Başlatma
Sistem, gerçek dünya kriz senaryolarını (Type Mismatch, Rate Limiting, Schema Extractor) simüle eden bir test paketi içerir.

1. Bağımlılıkları yükleyin:
   `pip install -r requirements.txt`

2. Tüm entegrasyon testlerini ve güvenlik simülasyonlarını çalıştırın:
   `py -3 verification_suite.py`

3. Etkileşimli kontrol panelini (Dashboard) başlatın:
   `py -3 -m streamlit run app.py`

*Not: Detaylı mimari şemalar ve AI Guardrail katmanının konfigürasyonları güvenlik amacıyla repoya dahil edilmemiştir.*