# Git İş Akışı

## Branch'ler

`main` her zaman çalışır durumda tutuluyor. Her iş için ayrı bir branch açıp pull request ile main'e alıyorum.

- `feature/...`: yeni fonksiyon veya DevOps adımı (ör. `feature/kontenjan-kontrolu`)
- `fix/...`: hata düzeltme
- `docs/...`: sadece doküman (ör. `docs/mimari`)

## Commit mesajları

Kısa ve Türkçe yazıyorum, başına türünü ekliyorum: `feat`, `fix`, `test`, `ci`, `docs`, `chore`.

```
feat: dolu etkinliğe kaydı 409 ile reddet
test: kontenjan dolu senaryosu için test
ci: Docker build adımı eklendi
```

`.env` ve şifre içeren adresler commit'lenmez.

## Pull request akışı

```bash
git switch main && git pull
git switch -c feature/katilimci-kaydi
# kod, test, commit
git push -u origin feature/katilimci-kaydi
gh pr create --base main
```

1. PR açıklamasına ilgili kartı yazıyorum (`Closes #12`).
2. CI yeşil olunca merge ediyorum, branch'i siliyorum.
3. PR merge olunca kart panoda Done'a geçiyor.

Hafta 12'den sonra main korumalı: PR olmadan ve CI geçmeden merge yapılamıyor.

## Haftalık branch planı

| Hafta | Branch'ler |
|---|---|
| 10 | `docs/gereksinimler`, `docs/mimari`, `feature/proje-iskeleti`, `feature/etkinlik-olusturma` |
| 11 | `feature/etkinlik-listeleme`, `feature/katilimci-kaydi`, `feature/kontenjan-kontrolu`, `feature/kayit-iptali`, `feature/web-arayuzu`, `docs/git-akisi` |
| 12 | `feature/entegrasyon`, `feature/birim-testleri`, `feature/ci-pipeline`, `feature/dependabot`, `feature/docker`, `feature/ci-docker` |
| 13 | `fix/iyilestirmeler`, `feature/render-deploy`, `feature/bulut-veritabani`, `feature/cd-pipeline`, `feature/monitoring`, `feature/guvenlik` |
| 14 | `docs/final`, `v1.0.0` etiketi |

Her branch'in hangi karta ait olduğu [kanban/tasks.csv](../kanban/tasks.csv) dosyasında yazıyor.
