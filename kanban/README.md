# Kanban

Proje GitHub Projects panosunda takip edilir: https://github.com/users/alimustafaekmen/projects/1/views/2

Kartlar GitHub Issue olarak açılmıştır (Hafta 10-14). Kartların listesi [tasks.csv](tasks.csv) dosyasında da bulunur.

## Sütunlar

- Todo: planlanan, henüz başlanmayan işler
- In Progress: üzerinde çalışılan işler
- Issues / Blocked: engellenen işler, nedeni karta yorum olarak yazılır
- Done: tamamlanan işler

## Kart formatı

Başlık `[ID] Görev adı` biçimindedir (ör. `[DEV-04] Etkinlik oluşturma`). Her kartta üç bölüm bulunur:

- Açıklama (Description)
- Kabul Kriterleri (Acceptance Criteria)
- Kanıt (Evidence): PR, commit, CI çalışması veya ekran görüntüsü linki

PR açıklamasına `Closes #<issue>` yazıldığında, PR merge edilince kart Done sütununa geçer.

## Haftalık rutin

Her hafta:

1. Kartların durumu ve kanıt linkleri güncellenir.
2. Panonun ekran görüntüsü `kanban/screenshots/Kanban_NN.Hafta.png` adıyla kaydedilir.
3. O haftanın görüntüsü ve 10. haftadan itibaren bütün görüntülerin ZIP'i OnlineBeykoz'a yüklenir.
