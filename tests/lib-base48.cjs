// v48: las pruebas heredadas (wd/ie/se/jefiro/v20) miran la base por posición y por sha256 tal como estaba en v47 (0c75c7463).
// La limpieza documentada de v48 (_v48/limpieza: retiradas por duplicado/no-persona, restauradas, cambios de nombre) la cambió a propósito.
// v47view(stones) devuelve la lista como era en v47: orden v47 (_v48/limpieza/orden-v47.json), retiradas de data/stones.json reinsertadas
// (menos las restauradas) y nombres anteriores de cambios-nombre.csv; lo posterior a v47 va al final. Si algo NO está documentado, las
// pruebas siguen fallando: una alteración sin documentar de la base no pasa.
const fs = require('fs'), path = require('path');
const L = path.join(__dirname, '..', '_v48', 'limpieza');
const J = f => JSON.parse(fs.readFileSync(path.join(L, f), 'utf8'));
function v47view(stones) {
  const order = J('orden-v47.json');
  const cur = new Map(stones.map(s => [s.id, s]));
  const back = new Map();
  for (const f of ['retiradas-2026-12-10.json', 'retiradas-2026-12-11.json']) for (const x of J(f)) if (x.archivo === 'data/stones.json' && x.registro) back.set(x.registro.id, x.registro);
  const names = new Map();
  fs.readFileSync(path.join(L, 'cambios-nombre.csv'), 'utf8').split('\n').slice(1).forEach(l => { const m = /^([^,]+),data\/stones\.json,(.*),([^,]*)$/.exec(l); if (m) names.set(m[1], m[2].replace(/^"|"$/g, '').replace(/""/g, '"')); });
  const seen = new Set(), out = [];
  for (const id of order) {
    let s = cur.get(id) || back.get(id);
    if (!s) throw new Error('v47view: falta ' + id + ' (ni en stones.json ni en las retiradas documentadas)');
    if (names.has(id)) s = { ...s, n: names.get(id) };
    out.push(s); seen.add(id);
  }
  for (const s of stones) if (!seen.has(s.id)) out.push(s);
  return out;
}
module.exports = { v47view };
