# Haftalık İlerleme

Her hafta Kanban panosunun görüntüsünü alıp aşağıdaki notları güncelliyorum. İşler planlandıkları haftada yazıyor;
F2-F4 (28 Kasım) ve SQLite kararı (PR #64, 8 Aralık) planladığımdan erken bitti. Hafta 14'ün kartlarını da
(dokümanlar, son testler, v1.0.0, rapor, teslim paketi, sunum hazırlığı, açık tema) 19 Aralık'ta bitirdim.

Hafta 10 ve 12 görüntülerini hafta bitmeden aldım (27 Kasım ve 8 Aralık). Bu yüzden F2-F4 Hafta 10'un, SQLite kararı
Hafta 12'nin görüntüsünde henüz Done değil. Hafta 14 görüntüsünü de bütün kartlar bitince, 19 Aralık'ta aldım.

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
- Sorunlar: Küçük bir uygulama için ayrı bir PostgreSQL sunucusu gereksizdi, sadece SQLite ile devam ettim. Planladığım
  Render'ın ücretsiz planında disk kalıcı değil, kayıtlar silinecekti; Cloudflare'e geçtim. İlk yayın bilgisayarımdaki
  konteynere bağlıydı, bilgisayar kapanınca site de kapanıyordu; uygulamayı ve veritabanını Cloudflare'in içine taşıdım.
  Kurulum için fazla dosya birikmişti, paketleri tekrar `requirements.txt`'ye alıp kök klasörü 16 dosyadan 9'a indirdim.
- Plan: Sunumu süre tutarak prova etmek, teslim dosyalarını OnlineBeykoz'a yüklemek
- Kanıt: PR #64, #74-#76, #81-#84, #87, #88, #90, #92, #94, #96, #97, v1.0.0 sürümü ve canlı site

## Hafta 14 (21-27 Aralık)

- Done: README ve dokümanların son hâli, son testler, v1.0.0 sürümü, final raporu, teslim paketi, sunum hazırlığı,
  sitenin açık teması. Hepsini hafta başlamadan, 19 Aralık'ta bitirdim.
- Devam eden: -
- Sorunlar: Dokümanlarda eskimiş bilgiler kalmıştı, kodla karşılaştırıp düzelttim.
- Plan: Sunum provası, teslim ve sunum
- Kanıt: PR #97, #102, #103, #106, v1.0.0 sürümü
