# Kanban

Projeyi GitHub Projects panosunda takip ediyorum: https://github.com/users/alimustafaekmen/projects/1/views/2

Kartlar GitHub Issue olarak açıldı (Hafta 10-14). Kartların listesi [tasks.csv](tasks.csv) dosyasında da var.

## Sütunlar

- Todo: planlandı, başlanmadı
- In Progress: üzerinde çalışıyorum
- Issues / Blocked: takıldığım işler, nedeni karta yorum olarak yazılır
- Done: tamamlandı

## Kart formatı

Başlık `[ID] Görev adı` şeklinde (ör. `[DEV-04] Etkinlik oluşturma`). Her kartta üç bölüm var:

- Açıklama (Description)
- Kabul Kriterleri (Acceptance Criteria)
- Kanıt (Evidence): PR, commit, CI çalışması veya ekran görüntüsü linki

PR açıklamasına `Closes #<issue>` yazınca PR merge olduğunda kart Done'a geçiyor.

## Haftalık rutin

Her haftanın sonunda:

1. Kartların durumunu ve kanıt linklerini güncelliyorum.
2. Panonun ekran görüntüsünü `kanban/screenshots/Kanban_NN.Hafta.png` adıyla kaydediyorum.
3. `make kanban-snapshot WEEK=NN` o haftanın görüntüsünü ve `Kanban_10-NN.Hafta.zip` dosyasını hazırlıyor, ikisini
   OnlineBeykoz'a yüklüyorum.
