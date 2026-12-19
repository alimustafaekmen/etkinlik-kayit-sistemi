# Gereksinimler

## Amaç

Uygulamanın amacı, tiyatro provası, kitap sohbeti, yürüyüş gibi öğrenci ve kulüp etkinlikleri için kayıt almak ve kontenjanın
aşılmasını önlemektir. Ders DevOps ağırlıklı olduğu için uygulama beş temel fonksiyonla sınırlandırılmıştır. Kullanıcı girişi
bulunmadığından etkinliği oluşturan ve kayıt olan kişiler aynı sayfaları kullanır.

## Fonksiyonel gereksinimler

- F1 Etkinlik oluşturma: Ad (3-120 karakter), konum, gelecekte bir tarih ve 1-10.000 arası kontenjan zorunludur,
  açıklama isteğe bağlıdır. Hatalı alanlar ayrı ayrı gösterilir (400), başarılı olursa 201 döner.
- F2 Listeleme ve detay: Etkinlikler tarihe göre sıralanır, kayıtlı sayısı ve kalan yer görünür. Ad veya konuma göre
  arama yapılabilir, büyük/küçük harf ve Türkçe karakter farkı sonucu değiştirmez. Olmayan etkinlik 404 döner.
  Katılımcı listesinde soyad kısaltılır (Ayşe Y.), e-posta gösterilmez.
- F3 Katılımcı kaydı: Ad soyad ve geçerli e-posta ile kayıt olunur. Aynı e-posta aynı etkinliğe ikinci kez
  kaydolamaz (409), büyük/küçük harf farkı dikkate alınmaz.
- F4 Kontenjan kontrolü: Kontenjan dolunca yeni kayıt reddedilir (409 `capacity_full`). Aynı anda gelen isteklerde
  de kontenjan aşılmaz. Tarihi geçmiş etkinliğe kayıt yapılamaz (400).
- F5 Kayıt iptali: Katılımcı kayıtta kullandığı e-posta ve ad soyadla kaydını iptal eder, kalan yer bir artar.
  Bilgiler tutmazsa 404 döner. Tarihi geçmiş etkinlikte iptal yapılamaz (400).

## Fonksiyonel olmayan gereksinimler

- NFR-1 Test: En az 3 otomatik test, hedef %80 kapsam.
- NFR-2 CI: Her pull request'te lint ve testler otomatik çalışır. CI kırmızıysa merge yapılmaz.
  Merge edilen sürüm testlerden geçince otomatik yayınlanır.
- NFR-3 Docker: Uygulama Docker imajıyla çalışır, ayarlar ortam değişkenlerinden okunur.
- NFR-4 Bulut: Uygulama Cloudflare'de HTTPS ile yayınlanır. Kayıtlar SQLite'ta tutulur, yeni sürüm yüklenince silinmez.
- NFR-5 İzleme: Uygulama `/health` ve `/metrics` adreslerini sunar, logları JSON biçiminde yazar.
- NFR-6 Güvenlik: Gizli bilgiler kodda tutulmaz, konteyner root olmayan kullanıcıyla çalışır, formlarda CSRF koruması
  bulunur, SQL sorguları parametrelidir.
- NFR-7 Arayüz: Arayüz Türkçedir ve telefonda da okunabilir.

## Kapsam dışı

Kullanıcı hesabı, ödeme, e-posta bildirimi, bekleme listesi, etkinlik düzenleme ve silme.

## Demo senaryosu

1. Kontenjanı 2 olan "Kitap Sohbeti" oluşturulur. (F1)
2. Etkinlik listede "2 yer var" etiketiyle görünür. (F2)
3. Ayşe ve Mehmet kaydolur, etiket "Kontenjan dolu" olur. (F3)
4. Önceden açık kalan sayfadan Zeynep kaydolmaya çalışır ve "Kontenjan dolu (2/2)" mesajını alır. (F4)
5. Mehmet kaydını iptal eder, Zeynep kaydolabilir. (F5)
