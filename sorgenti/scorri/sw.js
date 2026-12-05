/* Memoria locale del prototipo Scorri (Stefano 3/12/2026 19:00 «di nuovo tutto lentissimo»).
   L'anteprima risponde «no-store» a ogni file: senza questa memoria il telefono riscarica tutto a ogni apertura
   (dati 2,1 MB, foto, file delle province, posizioni della mappa). Qui si conservano:
   - per sempre i file col nome che cambia quando cambia il contenuto (dati.<impronta>.json, det.*, cr.*, fotom.*,
     le foto f/*.webp, la libreria della mappa, i caratteri): se il contenuto cambia, cambia il nome;
   - le posizioni della mappa (coord.json), i ritratti disegnati (ritratti.json, 5/12) e la mappa del sito: si usano subito dalla memoria e si aggiornano dietro;
   - la pagina e manifest.json: sempre dalla rete, la memoria solo se la rete manca.
   Niente di Google, niente di esterno: solo file dello stesso sito. */
const MEM = "ach-scorri-1";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil((async () => {
  /* radice.py (Stefano 3/12 20:50): alla radice questa memoria prende il posto di quella della guida classica (achp-*) */
  for (const k of await caches.keys()) if ((k.startsWith("ach-scorri-") || k.startsWith("achp-")) && k !== MEM) await caches.delete(k);
  await self.clients.claim();
})()));
const FISSO = /(\.[0-9a-f]{10}\.(json|js|css)$)|(\/f\/[^/]+\.webp$)|(\/lib\/)|(\/font\/)/;
const AGGIORNA = /(\/coord\.json$)|(\/ritratti\.json$)|(\/sitemap-1\.xml$)|(\/eventi-qui\.json$)|(\/biglietti-partner\.json$)/;
self.addEventListener("fetch", (e) => {
  const r = e.request;
  if (r.method !== "GET") return;
  const u = new URL(r.url);
  if (u.origin !== self.location.origin) return;
  if (FISSO.test(u.pathname)) {
    e.respondWith(caches.open(MEM).then(async (c) => {
      const m = await c.match(r);
      if (m) return m;
      const n = await fetch(r);
      if (n.ok) c.put(r, n.clone());
      return n;
    }));
  } else if (AGGIORNA.test(u.pathname)) {
    e.respondWith(caches.open(MEM).then(async (c) => {
      const m = await c.match(r);
      const rete = fetch(r).then((n) => { if (n.ok) c.put(r, n.clone()); return n; }).catch(() => m);
      return m || rete;
    }));
  } else if (r.mode === "navigate" || /manifest\.json$/.test(u.pathname)) {
    /* v23 (Stefano 3/12 20:43 «vedo ancora il vecchio»): la pagina si chiede sempre al sito (no-cache: se non è cambiata
       il sito risponde «uguale» in un attimo), così dopo una pubblicazione basta riaprirla per avere la versione nuova */
    e.respondWith(fetch(r.mode === "navigate" ? new Request(r.url, { cache: "no-cache", credentials: "same-origin" }) : r).then((n) => {
      if (n.ok) caches.open(MEM).then((c) => c.put(r, n.clone()));
      return n;
    }).catch(() => caches.match(r)));
  }
});
