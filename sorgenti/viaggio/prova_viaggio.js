// Prova del calcolo di «Organizza il viaggio» (25/12/2026) sui dati veri. uso: node sorgenti/viaggio/prova_viaggio.js
const fs = require("fs"), path = require("path"), V = path.join(__dirname, "..", "..", "viaggio"), M = require(path.join(V, "motore.js"));
let male = 0; const prova = (n, ok, d) => { if (!ok) male++; console.log((ok ? "ok   " : "MALE ") + n + (d !== undefined ? "  [" + d + "]" : "")) };
const C = JSON.parse(fs.readFileSync(path.join(V, "comuni.json"))).comuni, F = {};
fs.readdirSync(path.join(V, "d")).forEach(x => F[x.slice(0, 2)] = JSON.parse(fs.readFileSync(path.join(V, "d", x))));
function dati(c, modo) { const o = {}, b = [c[3], c[4]]; o[c[1]] = F[c[1]]; if (modo === "a") C.forEach(x => { if (M.km(b, [x[3], x[4]]) < M.RAGGIO.a + 5) o[x[1]] = F[x[1]] }); return M.leggi(o) }
const viaggio = (slug, x) => { const c = C.find(k => k[2] === slug), o = Object.assign({ base: [c[3], c[4]], nome: c[0], pv: c[1], giorno: "2026-12-29", giorni: 2, modo: "p", ritmo: "giusto", cat: [] }, x), D = dati(c, o.modo); return { D, o, G: M.componi(D, o) } };
const luoghi = g => g.righe.filter(r => r.x.t === "luogo").map(r => r.x);

prova("tramonto a Bologna il 21/12 verso le 16:40", Math.abs(M.tramonto("2026-12-21", [44.49, 11.34]) - 998) < 6, M.hhmm(M.tramonto("2026-12-21", [44.49, 11.34])));
prova("tramonto a Roma il 21/6 verso le 20:49 (ora legale)", Math.abs(M.tramonto("2027-06-21", [41.9, 12.5]) - 1249) < 6, M.hhmm(M.tramonto("2027-06-21", [41.9, 12.5])));
prova("Pasqua 2027 è il 28 marzo", M.pasqua(2027) === "2027-03-28" && M.festa("2027-03-29") === "Pasquetta");
let doppi = 0, orari = 0, lontani = 0, chiusi = 0, lunghi = 0, tot = 0;
for (const c of C.filter((_, i) => i % 9 === 0)) for (const modo of ["p", "a"]) {
  const { D, o, G } = viaggio(c[2], { modo, ritmo: ["calmo", "giusto", "pieno"][tot % 3], giorni: 3 }); tot++;
  const l = G.flatMap(luoghi).map(p => p.id); if (new Set(l).size !== l.length) doppi++;
  G.forEach(g => { let t = 0; g.righe.forEach(r => { if (r.a < t || r.b <= r.a) orari++; t = r.b }); if (g.fine > M.RITMO[o.ritmo].fine + 75) lunghi++; luoghi(g).forEach(p => { if (M.km(o.base, p.q) > (modo === "a" ? M.RAGGIO.a : g.modo === "a" ? 20 : M.RAGGIO.p) + .01) lontani++ }) });
}
prova("nessun luogo due volte nello stesso viaggio", !doppi, tot + " viaggi");
prova("gli orari vanno sempre avanti", !orari, orari); prova("nessuna tappa fuori dal raggio scelto", !lontani, lontani); prova("le giornate non sforano", !lunghi, lunghi);
const mor = viaggio("morcone-bn", { giorno: "2026-12-27", giorni: 3 }); prova("paese piccolo a piedi: finiti i luoghi vicini il giorno si fa in auto, e lo dice", mor.G.every(g => luoghi(g).length > 1) && mor.G.some(g => g.modo === "a" && g.avvisi.some(a => /serve l'auto/.test(a))), mor.G.map(g => g.modo + luoghi(g).length).join(" "));
const ces = viaggio("cesena-fc", { giorno: "2026-12-27", giorni: 3, mangia: 1 }); prova("Cesena: finiti i locali vicini, la cena propone i più vicini oltre e lo segna", ces.G.every(g => g.cena && (!g.altCena[0].oltre || g.altCena[0].k > 1)) && ces.G.some(g => g.altCena[0].oltre));
/* col buio non si va per scavi, castelli all'aperto e natura (27/12/2026: Castel d'Asso alle 18:05 del 28 dicembre) */
{ let buie = 0, gg = 0, n = 0; for (const c of C.filter((_, i) => i % 40 === 0)) for (const modo of ["p", "a"]) for (const ritmo of ["giusto", "pieno"]) viaggio(c[2], { modo, ritmo }).G.forEach(g => { gg++; n += luoghi(g).length; g.righe.forEach(r => { if (M.scuro(r.x, g.giorno) && r.a > g.sole - M.LUCE) buie++ }) });
  prova("d'inverno nessuna tappa all'aperto comincia col buio, e le giornate restano piene", !buie && n / gg > 4.5, gg + " giorni, " + (n / gg).toFixed(1) + " tappe al giorno");
  const v = "vetralla-vt--", w = "viterbo-vt--", t = [[v + "necropoli-di-grotta-porcina", v + "santuario-di-demetra-a-macchia-delle-valli", v + "necropoli-rupestre-di-norchia", w + "necropoli-rupestre-di-castel-d-asso", "tuscania-vt--museo-archeologico-nazionale-di-tuscania"]];
  const x = viaggio("tuscania-vt", { modo: "a", giorni: 1, giorno: "2026-12-28", ritmo: "pieno" }), si = l => M.componi(x.D, Object.assign({}, x.o, { fissi: l }))[0]; t[0] = t[0].filter(i => x.D.id[i]);
  const prima = si(t).righe.filter(r => r.buio).length, dopo = M.allaLuce(x.D, x.o, t, [[w + "palazzo-dei-papi"]]), g = si(dopo);
  prova("giro degli scavi a dicembre: la tappa col buio lascia il posto a una riserva al coperto", t[0].length >= 4 && prima > 0 && !g.righe.some(r => r.buio) && dopo[0].includes(w + "palazzo-dei-papi"), prima + " col buio, poi " + g.righe.map(r => r.x.n + " " + M.hhmm(r.a)).join(", "));
  const est = Object.assign({}, x.o, { giorno: "2027-06-15" }); prova("lo stesso giro a giugno non cambia", JSON.stringify(M.allaLuce(x.D, est, t, [[]])) === JSON.stringify(t)); }
const fe = viaggio("ferrara-fe"); prova("Ferrara, due giorni a piedi: Castello, Diamanti e un pranzo al giorno", fe.G.flatMap(luoghi).some(p => /Castello Estense/.test(p.n)) && fe.G.flatMap(luoghi).some(p => /Diamanti/.test(p.n)) && fe.G.every(g => g.pranzo && g.cena && g.pranzo !== g.cena));
const mus = viaggio("firenze-fi", { cat: [1] }); prova("chi sceglie solo musei ha solo musei", mus.G.flatMap(luoghi).every(p => p.cat === 1));
const id = luoghi(fe.G[0])[1].id, n = M.cambia(fe.D, fe.o, fe.G, 0, id); prova("«Cambia» propone un luogo che non c'è già", n && !fe.G.flatMap(luoghi).includes(n), n && n.n);
const fissi = [["ferrara-fe--castello-estense"], []]; const f = M.componi(fe.D, Object.assign({}, fe.o, { fissi })); prova("un viaggio ritoccato tiene solo le tappe scelte", luoghi(f[0]).length === 1 && luoghi(f[1]).length === 0);
let ko = 0, gg = 0; for (let k = 0; k < 28; k++) { const x = viaggio("ferrara-fe", { giorno: M.piu("2026-12-26", k), giorni: 1 }); gg++; x.G[0].righe.forEach(r => { if (r.x.t === "luogo" && M.chiuso(r.x, x.G[0].giorno)) ko++; if (r.chiuso) ko++ }) }
prova("Ferrara: in 28 giorni di fila nessuna tappa chiusa", !ko, gg + " giorni, " + ko + " errori");
/* 27/12/2026: nel browser il motore deve arrivare alla pagina (una funzione con lo stesso nome della finestra lo aveva spento, e qui non si vedeva) */
(function(){var w={};new Function("window","module",fs.readFileSync(path.join(V,"motore.js"),"utf8"))(w,undefined);prova("il motore si carica anche nel browser",!!w.VIAGGIO&&!!w.VIAGGIO.componi)})();
/* 27/12/2026: periodi di chiusura (lavori, inverno) */
(function(){var o={w:[0,1,2,3,4,5,6].map(function(){return [[600,1080]]})},p=function(x){return {ore:Object.assign({},o,{x:x})}};
prova("chiuso per lavori: nessun giorno", M.chiuso(p([["2026-01-01","2027-12-31"]]),"2027-05-04"));
prova("pausa invernale a cavallo dell'anno", M.chiuso(p([[1101,331]]),"2027-01-04")&&M.chiuso(p([[1101,331]]),"2026-12-04")&&!M.chiuso(p([[1101,331]]),"2027-04-01"));
prova("chiusura senza orari: chiuso in quei giorni, poi non si sa", M.chiuso({ore:{s:[],x:[["2026-12-14","2027-02-28"]]}},"2027-01-10")&&M.aperto({ore:{s:[],x:[["2026-12-14","2027-02-28"]]}},"2027-05-10")===null)})();
/* 27/12/2026 (Stefano): giro ad anello, ordine a mano, mai pizzerie a pranzo */
{ let piz = 0, pr = 0, tot = 0, best = 0; const giro = l => l.reduce((t, p, i) => t + M.strada(p.q, l[(i + 1) % l.length].q, "p").k, 0), perm = l => l.length < 2 ? [l] : l.flatMap((x, i) => perm([...l.slice(0, i), ...l.slice(i + 1)]).map(r => [x, ...r]));
  for (const c of C.filter((_, i) => i % 60 === 0)) viaggio(c[2], {}).G.forEach(g => { if (g.pranzo) { pr++; if (g.pranzo.pz || g.altPranzo.some(x => x.r.pz)) piz++ } const l = luoghi(g); if (g.modo === "p" && l.length > 3 && l.length < 7) { tot += giro(l); best += Math.min(...perm(l.slice(1)).map(r => giro([l[0], ...r]))) } });
  prova("mai una pizzeria proposta a pranzo", !piz && pr > 40, pr + " pranzi"); prova("a piedi il giro è ad anello: al massimo un quarto più lungo dell'anello più corto (gli orari di apertura comandano)", tot / best < 1.25, (tot / best).toFixed(2));
  const v = viaggio("ravenna-ra", { giorni: 1, giorno: "2026-12-28" }), ids = luoghi(v.G[0]).map(p => p.id), giu = ids.slice().reverse(), m = k => M.componi(v.D, Object.assign({}, v.o, { fissi: [giu], man: [k] }))[0];
  prova("ordine a mano: le tappe restano come le hai messe", [0, 1, 3, giu.length].every(k => luoghi(m(k)).map(p => p.id).join() === giu.join()));
  prova("ordine a mano: il pranzo sta dove l'hai messo", [0, 1, 3, giu.length].every(k => m(k).righe.findIndex(r => r.x.t === "locale") === k));
  prova("ordine a mano: gli orari vanno avanti e la cena viene dopo le tappe", [0, 2, giu.length].every(k => { const g = m(k); return g.righe.every((r, i) => !i || r.a >= g.righe[i - 1].b) && g.cenaAlle >= g.righe[g.righe.length - 1].b }));
  prova("un pranzo tardi lo dice", m(giu.length).righe.some(r => r.x.t === "locale" && r.avvisi.length)); prova("una tappa nuova entra dove allunga meno l'anello", M.posto([{ q: [0, 0] }, { q: [0, 1] }, { q: [1, 1] }, { q: [1, 0] }], { q: [1.05, .5] }) === 3); }
/* 27/12/2026 19:44 (Stefano): ore scelte per pranzo, cena e visite, compatibili con le aperture; eventi fermi */
{ let n = 0, giusti = 0, avv = 0, monot = 0, fuoriOra = 0, ore = 0, vis = 0, visOk = 0, muti = 0;
  for (const c of C.filter((_, i) => i % 40 === 7)) { const v = viaggio(c[2], { giorni: 1 }), g0 = v.G[0]; if (!g0.pranzo || luoghi(g0).length < 3) continue; const ids = luoghi(g0).map(p => p.id), con = pin => M.componi(v.D, Object.assign({}, v.o, { fissi: [ids], orari: [pin], tavole: { p0: g0.pranzo.id } }))[0];
    for (const h of [735, 780, 825]) { const g = con({ p: h, c: 1230 }), r = g.righe.find(x => x.x.t === "locale"); n++; if (r.a === h) giusti++; else if (r.a > h && r.avvisi.length) avv++; if (g.righe.every((x, i) => !i || x.a >= g.righe[i - 1].b) && g.cenaAlle === 1230) monot++ }
    luoghi(g0).forEach(p => { const b = M.oreBuone(p, g0.giorno, "", v.o.base), ap = M.aperto(p, g0.giorno); b.l.forEach(m => { ore++; if (ap && !ap.some(f => m >= f[0] && m < f[1])) fuoriOra++ }); const m = b.l[b.l.length >> 1]; if (m == null) return; const g = con({ [p.id]: m }), r = g.righe.find(x => x.x === p); vis++; if (r.a === m && !r.chiuso) visOk++; else if (!r.avvisi.length) muti++ }) }
  prova("il pranzo resta all'ora scelta, o si dice perché no", giusti + avv === n && giusti / n > .9, giusti + "/" + n); prova("con le ore scelte la giornata va avanti senza sovrapposizioni e la cena è all'ora scelta", monot === n, monot + "/" + n);
  prova("si possono scegliere solo ore in cui è aperto", !fuoriOra && ore > 500, ore); prova("una visita resta all'ora scelta, o si dice perché no", !muti && visOk / vis > .85, visOk + "/" + vis);
  const v = viaggio("ravenna-ra", { giorni: 1, giorno: "2026-12-28" }), l = luoghi(v.G[0]), ev = { t: "evento", id: "e:RA:prova", tipo: "v", n: "Visita di prova", c: "Ravenna", pv: "RA", dal: "2026-12-28", al: "2026-12-28", ora: "11:00", q: l[2].q }; v.D.id[ev.id] = ev;
  const f = (man, pin) => M.componi(v.D, Object.assign({}, v.o, { fissi: [l.map(p => p.id).concat(ev.id)], man: [man], orari: [pin || {}] }))[0], e1 = f(null).righe.find(r => r.x === ev), e2 = f(null, { p: 735 }).righe.find(r => r.x === ev);
  prova("un evento con la sua ora resta fermo, anche se cambi il pranzo", e1.a === 660 && e2.a === 660); prova("se con l'ordine a mano all'evento si arriva tardi, lo dice", f(2).righe.find(r => r.x === ev).avvisi.some(a => /Comincia alle 11:00/.test(a)));
  const sp = Object.assign({}, ev, { id: "e:RA:sera", tipo: "s", ora: "20:30" }); v.D.id[sp.id] = sp; const gs = M.componi(v.D, Object.assign({}, v.o, { fissi: [l.map(p => p.id).concat(sp.id)], orari: [{ c: 1200 }] }))[0]; prova("la cena che si sovrappone a uno spettacolo lo dice", gs.rigaCena.avvisi.some(a => /20:30/.test(a)));
  const x = l[l.length - 1], g = v.G[0], seq = M.colloca(l, x, v.o, g, { [x.id]: 570 }); prova("in un giorno a mano la tappa portata al mattino passa davanti", seq[0] === x && seq.slice(1).map(p => p.id).join() === l.slice(0, -1).map(p => p.id).join()); }
/* 29/12/2026 (Stefano 19:16 «se non è inclusa sia almeno proposta»): il comune scelto entra nel viaggio, e chi resta fuori si propone */
{ const v = viaggio("lugo-ra", { giorni: 2, modo: "a" }), ids = v.G.flatMap(g => g.righe.map(r => r.x.id)); prova("due giorni a Lugo in auto: la Rocca di Lugo c'è", ids.includes("lugo-ra--rocca-di-lugo"), ids.join(" "));
  const r = viaggio("ravenna-ra", { giorni: 3, modo: "a" }), f = M.restano(r.D || D, r.o, r.G, 0, 4), nel = r.G.flatMap(g => g.righe.map(z => z.x.id)), fu = f.casa.concat(f.rocche).map(z => z.x.id); prova("a Ravenna la Rocca di Lugo è almeno proposta, e niente di già nel viaggio", (nel.includes("lugo-ra--rocca-di-lugo") || fu.includes("lugo-ra--rocca-di-lugo")) && !fu.some(i => nel.includes(i)), fu.join(" ")); }
const ma = viaggio("ferrara-fe", { giorni: 1 }); prova("di martedì niente Castello né Trattoria da Noemi", !ma.G[0].righe.some(r => /Castello Estense|Noemi/.test(r.x.n)) && !/Noemi/.test(ma.G[0].cena.n));
const e = { dal: "2026-12-01", al: "2027-02-01", tipo: "s", date: ["2026-12-30"] }; prova("uno spettacolo con le date esce solo in quelle date", M.giorniEvento(e, "2026-12-30") === 2 && M.giorniEvento(e, "2026-12-29") === 0);
prova("un cartellone lungo senza date è «da controllare»", M.giorniEvento({ dal: "2026-12-01", al: "2027-02-01", tipo: "s" }, "2026-12-29") === 1);
prova("Google Maps riceve tutte le tappe", /origin=.*waypoints=.*travelmode=walking/.test(M.mappe([[1, 2], [3, 4], [5, 6]], "p")));
prova("nessuna traccia di Google nei dati", !fs.readdirSync(path.join(V, "d")).some(x => /place_id|ChIJ|maps\.google|googleusercontent/.test(fs.readFileSync(path.join(V, "d", x), "utf8"))));
const rif = Object.keys(JSON.parse(fs.readFileSync(path.join(__dirname, "foto-da-rifare.json"), "utf8")).foto), tutti = M.leggi(F); prova("le foto di un altro posto non si vedono", rif.every(i => !tutti.id[i] || !tutti.id[i].foto), rif.length);
const html = fs.readFileSync(path.join(V, "index.html"), "utf8"); prova("ogni file della pagina ha l'impronta giusta (altrimenti: python3 sorgenti/viaggio/versioni.py)", ["stile.css", "inglese.js", "motore.js", "base.js", "elenco.js", "vista.js", "ia.js"].every(f => html.includes('"' + f + "?v=" + require("crypto").createHash("md5").update(fs.readFileSync(path.join(V, f))).digest("hex").slice(0, 8) + '"')));
/* «Imposta il viaggio»: le impronte dei suoi file, e i dati rifatti insieme a quelli del viaggio */
{ const D = path.join(V, "imposta"), pg = fs.readFileSync(path.join(D, "index.html"), "utf8"), I = JSON.parse(fs.readFileSync(path.join(D, "indice.json"), "utf8")); prova("imposta: ogni file ha l'impronta giusta", ["stile.css", "frasi.js", "cuore.js", "imposta.js"].every(f => pg.includes('"' + f + "?v=" + require("crypto").createHash("md5").update(fs.readFileSync(path.join(D, f))).digest("hex").slice(0, 8) + '"')));
  const LL = JSON.parse(fs.readFileSync(path.join(D, "luoghi.json"), "utf8")).l; const pv = [...new Set(I.comuni.filter(c => c[6]).map(c => c[1]))]; let n = 0, fuori = 0; pv.forEach(p => { const f = JSON.parse(fs.readFileSync(path.join(D, "fatti", p + ".json"), "utf8")); if (f.v !== I.v) fuori++; const d = new Set(JSON.parse(fs.readFileSync(path.join(V, "d", p + ".json"), "utf8")).l.map(x => Array.isArray(x) ? x[0] : x.id)); f.l.forEach(x => { n++; if (!d.has(x[0])) fuori++ }) }); prova("imposta: ogni luogo è anche nel viaggio", !fuori && n === LL.length, fuori + " " + n + " " + LL.length) }
console.log(male ? male + " MALE" : "tutto a posto"); process.exit(male ? 1 : 0);
