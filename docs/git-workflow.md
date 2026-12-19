# Git İş Akışı

## Branch'ler

Her iş için ayrı bir branch açılır ve değişiklikler pull request ile `main` dalına alınır.

- `feature/...`: yeni fonksiyon veya DevOps adımı (ör. `feature/kontenjan-kontrolu`)
- `fix/...`: hata düzeltme
- `refactor/...`: davranışı değiştirmeyen düzenleme
- `docs/...`: doküman, haftalık ilerleme notu ve pano görüntüsü (ör. `docs/mimari`)

## Commit mesajları

Commit mesajları kısa ve Türkçe yazılır, başına değişikliğin türü eklenir: `feat`, `fix`, `refactor`, `test`, `build`, `ci`,
`docs`, `chore`. `deps` ile başlayanlar Dependabot'a aittir.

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

1. PR açıklamasına ilgili kart yazılır (`Closes #12`).
2. CI başarılı olunca PR merge edilir.
3. PR merge edilince kart panoda Done sütununa geçer.
4. Merge edilen `feature/` branch'leri ders kanıtı olarak saklanır, diğerleri silinir.

`main` dalı Hafta 12'den beri korumalıdır. PR açılmadan ve CI başarılı olmadan merge yapılamaz.

Kartların branch bilgisi [kanban/tasks.csv](../kanban/tasks.csv) dosyasında, merge edilen PR'lar
[GitHub'da](https://github.com/alimustafaekmen/etkinlik-kayit-sistemi/pulls?q=is%3Apr+is%3Amerged).
