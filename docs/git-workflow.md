# Git İş Akışı

## Branch'ler

`main` her zaman çalışır durumda tutuluyor. Her iş için ayrı bir branch açıp pull request ile main'e alıyorum.

- `feature/...`: yeni fonksiyon veya DevOps adımı (ör. `feature/kontenjan-kontrolu`)
- `fix/...`: hata düzeltme
- `refactor/...`: davranışı değiştirmeyen düzenleme
- `docs/...`: doküman ve haftalık kapanış (ör. `docs/mimari`)

## Commit mesajları

Kısa ve Türkçe yazıyorum, başına türünü ekliyorum: `feat`, `fix`, `refactor`, `test`, `build`, `ci`,
`docs`, `chore`. `deps` ile başlayanları Dependabot açıyor.

```
feat: dolu etkinliğe kaydı 409 ile reddet
test: kontenjan dolu senaryosu için test
ci: Docker build adımı eklendi
```

`.env`, şifre ve token commit'lenmez.

## Pull request akışı

```bash
git switch main && git pull
git switch -c feature/katilimci-kaydi
# kod, test, commit
git push -u origin feature/katilimci-kaydi
gh pr create --base main
```

1. PR açıklamasına ilgili kartı yazıyorum (`Closes #12`).
2. CI yeşil olunca merge ediyorum.
3. PR merge olunca kart panoda Done'a geçiyor.
4. Merge edilen `feature/` branch'lerini ders kanıtı olarak bırakıyorum, diğerlerini siliyorum.

Hafta 12'den sonra main korumalı: PR olmadan ve CI geçmeden merge yapılamıyor.

Hangi işin hangi branch'te yapıldığı [kanban/tasks.csv](../kanban/tasks.csv) dosyasında, merge edilen PR'lar
[GitHub'da](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/pulls?q=is%3Apr+is%3Amerged).
