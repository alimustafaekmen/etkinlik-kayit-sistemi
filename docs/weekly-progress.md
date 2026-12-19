# Haftalık İlerleme

Bu dosyada her haftanın tamamlanan işleri, karşılaşılan sorunlar ve sonraki haftanın planı yer alır. İşler, planlandıkları
haftanın altında gösterildi. Bazı işler planlanandan erken tamamlandı: F2-F4 28 Kasım'da, SQLite kararı (PR #64) 8
Aralık'ta, Hafta 14'ün kartları 19 Aralık'ta.

Pano görüntüleri hafta bitmeden alındı: 10. haftanınki 27 Kasım'da, 11. haftanınki 3 Aralık'ta, 12. haftanınki 8 Aralık'ta,
13 ve 14. haftalarınki 19 Aralık'ta. Bu nedenle F2-F4 Hafta 10'un, SQLite kararı Hafta 12'nin görüntüsünde henüz Done
sütununda değildir.

## Hafta 10 (23-29 Kasım)

- Done: Git deposu, Kanban panosu, gereksinimler, mimari ve veri modeli, proje iskeleti, F1 etkinlik oluşturma
- Devam eden: Kayıt iptali (F5), 28 Kasım'da başlandı
- Sorunlar: Bilgisayardaki Python 3.9 sürümü proje için yeterli olmadı, uv ile proje klasöründe Python 3.12 ortamı kuruldu.
- Plan: F2-F5 ve web arayüzü
- Kanıt: depo, pano, `docs/requirements.md`, `docs/architecture.md`, iskelet ve F1 PR'ları

## Hafta 11 (30 Kasım - 6 Aralık)

- Done: Listeleme ve detay (F2), katılımcı kaydı (F3), kontenjan kontrolü (F4), kayıt iptali (F5), web arayüzü
- Devam eden: -
- Sorunlar: İki kişinin son yere aynı anda kaydolması durumunda kontenjan aşılabilirdi. Bunu önlemek için boş yer kontrolü
  ve kayıt, kilitli tek bir transaction içinde yapıldı. İlk pano görüntüsünde Done sütununun altı kesik çıktığı için
  görüntü yeniden alındı.
- Plan: Hata yönetimi ve entegrasyon, testler, CI, Docker
- Kanıt: merge edilen PR'lar, uygulama demosu

## Hafta 12 (7-13 Aralık)

- Done: Entegrasyon ve hata yönetimi, birim testleri (39 test), GitHub Actions CI, main koruması, Dependabot,
  Dockerfile ve Docker Compose, CI'da Docker build ve GHCR
- Devam eden: -
- Sorunlar: Dependabot'un ilk PR'ları, Docker kontrolü CI'a eklenmeden önce açıldığı için main koruması merge işlemine izin
  vermedi. Dallar `@dependabot rebase` ile güncellendi ve CI yeniden çalıştırıldı. GHCR'ye ilk push "denied" hatası verdi,
  paket oluştuktan sonra iş yeniden çalıştırılınca sorun çözüldü.
- Plan: Render, CD, izleme ve güvenlik kontrolleri
- Kanıt: yeşil ve kırmızı CI çalışmaları, kapalı merge düğmesi (PR #54), GHCR imajı, Dependabot PR'ları

## Hafta 13 (14-20 Aralık)

- Done: Sitenin Cloudflare'de yayınlanması, `/health` ve `/metrics`, JSON loglar, Cloudflare istek sayıları, güvenlik
  kontrolleri, Türkçe arama ve iptal hataları, veritabanı kısıtları, arayüzün yenilenmesi, öğrenci kulüplerine uygun
  örnek etkinlikler, klasörlerin ve kurulumun sadeleştirilmesi, çift tıklamada aynı etkinliğin iki kez eklenmemesi,
  main'den otomatik deploy
- Devam eden: -
- Sorunlar: Uygulamanın boyutu ayrı bir PostgreSQL sunucusu gerektirmediği için SQLite ile devam edildi. Render'ın ücretsiz
  planında disk kalıcı olmadığından Cloudflare'e geçildi. İlk yayında site geliştirme bilgisayarındaki konteynerden
  çalışıyor ve bilgisayar kapanınca site de kapanıyordu. Bu sorun uygulama ve veritabanı Cloudflare'e taşınarak çözüldü.
  Sayısı artan kurulum dosyaları sadeleştirildi, paketler yeniden `requirements.txt` dosyasında toplandı ve kök
  klasördeki dosya sayısı 16'dan 9'a indi.
- Plan: Sunum provası, teslim dosyalarının OnlineBeykoz'a yüklenmesi
- Kanıt: PR #64, #74-#76, #81-#84, #87, #88, #90, #92, #94, #96, #97, v1.0.0 sürümü ve canlı site

## Hafta 14 (21-27 Aralık)

- Done: README ve dokümanların son hâli, son testler, v1.0.0 sürümü, final raporu, teslim paketi, sunum hazırlığı,
  sitenin açık teması. Bu işler hafta başlamadan, 19 Aralık'ta tamamlandı. Çalıştırma
  komutlarını anlatan DevOps rehberi de aynı gün eklendi.
- Devam eden: -
- Sorunlar: Dokümanlardaki bazı bilgiler eskimişti, kodla karşılaştırılarak güncellendi.
- Plan: Sunum provası, teslim ve sunum
- Kanıt: PR #97, #102, #103, #106, v1.0.0 sürümü
