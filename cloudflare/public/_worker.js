// pages.dev'e gelen istekleri Flask uygulamasının çalıştığı Durable Object'e iletir.

const KAPALI = `<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Site şu an açılamıyor</title>
<body><h1>Site şu an açılamıyor</h1><p>Birkaç dakika sonra tekrar deneyin. Kayıtlar silinmedi.</p>`;

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname.startsWith("/static/")) return env.ASSETS.fetch(request);
    try {
      // Veritabanının yeri ilk istekte belirlenir ve değişmez. eeur: Doğu Avrupa, Türkiye'ye en yakını
      return await env.APP.getByName(env.DB, { locationHint: "eeur" }).fetch(request);
    } catch (error) {
      console.error("uygulamaya ulaşılamadı", error);
      return new Response(KAPALI, {
        status: 503,
        headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" },
      });
    }
  },
};
