// Le ricette di Dishes lette dai suoi file (25/12/2026), per dati.py. uso: node sorgenti/viaggio/leggi_dishes.js achdishes USCITA.json
const fs = require("fs"), path = require("path"), [C, FUORI] = process.argv.slice(2), leggi = f => fs.readFileSync(path.join(C, f), "utf8");
const d = JSON.parse(eval(leggi("d/dati.js").match(/textContent=('[\s\S]*?');/)[1])), desc = JSON.parse(leggi(d.descf)), reg = {};
const slug = s => s.normalize("NFKD").replace(/[^\x00-\x7f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
const out = [];
for (let i = 0; i < d.n; i++) {
  const o = {}; for (const k of ["id", "nome", "prov", "com", "zone", "portata", "ric", "amb", "reg"]) o[k] = d.v[d.k.indexOf(k)][i];
  if (!o.prov) continue; const s = o.id || slug(o.nome); o.desc = desc[s] || "";
  if (!(o.reg in reg)) try { reg[o.reg] = JSON.parse(leggi("d/" + o.reg + ".json")) } catch (e) { reg[o.reg] = {} }
  o.vino = (reg[o.reg][s] || {}).vino || ""; out.push(o);
}
fs.writeFileSync(FUORI, JSON.stringify(out)); console.log("ricette con provincia", out.length, "con descrizione", out.filter(x => x.desc).length, "con vino", out.filter(x => x.vino).length);
