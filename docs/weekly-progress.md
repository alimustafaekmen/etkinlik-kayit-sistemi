# Haftalık İlerleme

Bu dosyada her haftanın tamamlanan işleri, karşılaşılan sorunlar ve sonraki haftanın planı yer alır. Bazı işler planlanan
haftadan önce tamamlandı, bunlar da planlandıkları haftanın altında yer alır.

## Hafta 10 (23-29 Kasım)

- Done: Git deposu, Kanban panosu, gereksinimler, mimari ve veri modeli, proje iskeleti, F1 etkinlik oluşturma
- Devam eden: Kayıt iptali (F5), hafta sonunda başlandı
- Sorunlar: Bilgisayardaki Python 3.9 sürümü proje için yeterli olmadı, uv ile proje klasöründe ayrı bir Python ortamı
  kuruldu.
- Plan: F2-F5 ve web arayüzü
- Kanıt: depo, pano, `docs/requirements.md`, `docs/architecture.md`, iskelet ve F1 PR'ları

## Hafta 11 (30 Kasım - 6 Aralık)

- Done: Listeleme ve detay (F2), katılımcı kaydı (F3), kontenjan kontrolü (F4), kayıt iptali (F5), web arayüzü
- Devam eden: -
- Sorunlar: İki kişinin son yere aynı anda kaydolması durumunda kontenjan aşılabilirdi. Bunu önlemek için boş yer kontrolü
  ve kayıt, kilitli tek bir transaction içinde yapıldı.
- Plan: Hata yönetimi ve entegrasyon, testler, CI, Docker
- Kanıt: merge edilen PR'lar, uygulama demosu

## Hafta 12 (7-13 Aralık)

- Done: Entegrasyon ve hata yönetimi, birim testleri (39 test), GitHub Actions CI, main koruması, Dependabot,
  Dockerfile ve Docker Compose, CI'da Docker build ve GHCR
- Devam eden: -
- Sorunlar: Dependabot'un ilk PR'ları, Docker kontrolü CI'a eklenmeden önce açıldığı için main koruması merge işlemine izin
  vermedi. Dallar `@dependabot rebase` ile güncellendi ve CI yeniden çalıştırıldı. GHCR'ye ilk push "denied" hatası verdi,
  iş yeniden çalıştırıldığında imaj yüklendi.
- Plan: Render, CD, izleme ve güvenlik kontrolleri
- Kanıt: yeşil ve kırmızı CI çalışmaları, kapalı merge düğmesi (PR #54), GHCR imajı, Dependabot PR'ları

## Hafta 13 (14-20 Aralık)

- Done: Sitenin Cloudflare'de yayınlanması, `/health` ve `/metrics`, JSON loglar, Cloudflare istek sayıları, güvenlik
  kontrolleri, arama ve kayıt iptalindeki Türkçe karakter hatasının düzeltilmesi, hatalı bilgilerin veritabanında da
  engellenmesi, arayüzün yenilenmesi, örnek etkinliklerin öğrenci kulüplerine göre düzenlenmesi, klasörlerin ve kurulumun
  sadeleştirilmesi, çift tıklamada aynı etkinliğin iki kez eklenmemesi, main'den otomatik deploy
- Devam eden: -
- Sorunlar: Render'ın ücretsiz planında disk kalıcı değildi, SQLite verilerinin kalıcı olması için Cloudflare seçildi.
  Etkinlik formunda düğmeye çift tıklandığında aynı etkinlik iki kez ekleniyordu, ikinci kez eklenmesi engellendi.
- Plan: Dokümanların son hâli, son testler, v1.0.0 sürümü, final raporu, teslim paketi ve sunum hazırlığı
- Kanıt: PR #74-#76, #81-#84, #87, #88, #90, #92, #94, #96 ve canlı site

## Hafta 14 (21-27 Aralık)

- Done: README ve dokümanların son hâli, son testler, v1.0.0 sürümü, final raporu, teslim paketi, sunum hazırlığı,
  çalıştırma komutlarını anlatan DevOps rehberi
- Devam eden: -
- Sorunlar: Dokümanlardaki bazı bilgiler eskimişti, kodla karşılaştırılarak güncellendi.
- Plan: Sunum provası, teslim ve sunum
- Kanıt: PR #97, #102-#104, #107-#112, v1.0.0 sürümü
