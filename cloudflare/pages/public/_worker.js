// pages.dev'e gelen bütün istekleri Flask uygulamasına iletir.
export default {
  async fetch(request, env) {
    try {
      // "etkinlikler" veritabanının adı, değişirse site boş bir veritabanıyla açılır.
      // eeur: Türkiye'ye en yakın bölge (Doğu Avrupa)
      return await env.APP.getByName("etkinlikler", { locationHint: "eeur" }).fetch(request);
    } catch (error) {
      console.error(error);
      return new Response("Site şu an açılamıyor, birkaç dakika sonra tekrar deneyin.", { status: 503 });
    }
  },
};
