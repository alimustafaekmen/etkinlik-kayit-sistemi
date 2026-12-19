# Haftalık İlerleme

Her hafta Kanban panosunun görüntüsünü alıp aşağıdaki notları güncelliyorum. İşleri planladığım haftanın altına yazdım.
Bazıları planladığımdan erken bitti: F2-F4 28 Kasım'da, SQLite kararı (PR #64) 8 Aralık'ta, Hafta 14'ün kartları 19
Aralık'ta.

Görüntüleri hafta bitmeden aldım: Hafta 10'u 27 Kasım'da, 11'i 3 Aralık'ta, 12'yi 8 Aralık'ta, 13 ve 14'ü 19 Aralık'ta.
Bu yüzden F2-F4 Hafta 10'un, SQLite kararı Hafta 12'nin görüntüsünde henüz Done değil.

## Hafta 10 (23-29 Kasım)

- Done: Git deposu, Kanban panosu, gereksinimler, mimari ve veri modeli, proje iskeleti, F1 etkinlik oluşturma
- Devam eden: Kayıt iptali (F5), 28 Kasım'da başladım
- Sorunlar: Bilgisayardaki Python 3.9 projeye uymadı, uv ile proje klasöründe Python 3.12 ortamı kurdum.
- Plan: F2-F5 ve web arayüzü
- Kanıt: depo, pano, `docs/requirements.md`, `docs/architecture.md`, iskelet ve F1 PR'ları

## Hafta 11 (30 Kasım - 6 Aralık)

- Done: Listeleme ve detay (F2), katılımcı kaydı (F3), kontenjan kontrolü (F4), kayıt iptali (F5), web arayüzü
- Devam eden: -
- Sorunlar: En çok kontenjan kısmını düşündüm. İki kişi son yere aynı anda kaydolursa kontenjan aşılabilir, bu yüzden
  saymayı ve eklemeyi baştan kilitli bir transaction içine aldım. İlk aldığım pano görüntüsünde Done sütununun altı
  kesikti, yeniden aldım.
- Plan: Hata yönetimi ve entegrasyon, testler, CI, Docker
- Kanıt: merge edilen PR'lar, uygulama demosu

## Hafta 12 (7-13 Aralık)

- Done: Entegrasyon ve hata yönetimi, birim testleri (39 test), GitHub Actions CI, main koruması, Dependabot,
  Dockerfile ve Docker Compose, CI'da Docker build ve GHCR
- Devam eden: -
- Sorunlar: Dependabot'un ilk PR'ları Docker kontrolü CI'a eklenmeden açılmıştı, main koruması bu yüzden merge'e izin
  vermedi; `@dependabot rebase` ile dalları güncelleyip CI'dan tekrar geçirdim. GHCR'ye ilk push "denied" hatası
  verdi, paket oluştuktan sonra job'u yeniden çalıştırınca geçti.
- Plan: Render, CD, izleme ve güvenlik kontrolleri
- Kanıt: yeşil ve kırmızı CI çalışmaları, kapalı merge düğmesi (PR #54), GHCR imajı, Dependabot PR'ları

## Hafta 13 (14-20 Aralık)

- Done: Sitenin Cloudflare'de yayınlanması, `/health` ve `/metrics`, JSON loglar, Cloudflare istek sayıları, güvenlik
  kontrolleri, Türkçe arama ve iptal hataları, veritabanı kısıtları, arayüzün yenilenmesi, öğrenci kulüplerine uygun
  örnek etkinlikler, klasörlerin ve kurulumun sadeleştirilmesi, çift tıklamada aynı etkinliğin iki kez eklenmemesi,
  main'den otomatik deploy
- Devam eden: -
- Sorunlar: Küçük bir uygulama için ayrı bir PostgreSQL sunucusuna gerek olmadığına karar verdim ve SQLite ile devam
  ettim. Render'ın ücretsiz planında disk kalıcı olmadığı için Cloudflare'e geçtim. İlk yayında site bilgisayarımdaki
  konteynerden çalışıyordu ve bilgisayar kapanınca site de kapanıyordu, uygulamayı ve veritabanını Cloudflare'e taşıdım.
  Kurulum dosyaları çoğalmıştı, paketleri tekrar `requirements.txt` dosyasına aldım. Kök klasördeki dosya sayısı 16'dan
  9'a indi.
- Plan: Sunumu süre tutarak prova etmek, teslim dosyalarını OnlineBeykoz'a yüklemek
- Kanıt: PR #64, #74-#76, #81-#84, #87, #88, #90, #92, #94, #96, #97, v1.0.0 sürümü ve canlı site

## Hafta 14 (21-27 Aralık)

- Done: README ve dokümanların son hâli, son testler, v1.0.0 sürümü, final raporu, teslim paketi, sunum hazırlığı,
  sitenin açık teması. Hepsini hafta başlamadan, 19 Aralık'ta bitirdim.
- Devam eden: -
- Sorunlar: Dokümanlarda eski bilgiler kalmıştı, kodla karşılaştırıp güncelledim.
- Plan: Sunum provası, teslim ve sunum
- Kanıt: PR #97, #102, #103, #106, v1.0.0 sürümü
