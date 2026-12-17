// Puerta de calidad: eslint (reglas recomendadas) sobre todo el JavaScript que se publica.
// Las herramientas viven fuera del repo (KL_LINT_TOOLS, por defecto /workspace/kl-auditoria-tools); ver tests/puerta-calidad.sh.
// Los scripts clásicos de una página comparten el ámbito global: cada página declara como globales SOLO los nombres de primer
// nivel (y window.X = …) de los scripts que esa página carga de verdad. Un nombre que no está en ninguno es un error (no-undef).
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
const tools = (process.env.KL_LINT_TOOLS || "/workspace/kl-auditoria-tools") + "/";
const req = createRequire(tools);
const js = req("@eslint/js");
const globals = req("globals");
const espree = req("espree");
const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..");

function topNames(file, withWindow = true) {
  const ast = espree.parse(readFileSync(join(ROOT, file), "utf8"), { ecmaVersion: 2022, sourceType: "script" });
  const out = new Set();
  for (const n of ast.body) {
    if (n.type === "FunctionDeclaration" || n.type === "ClassDeclaration") out.add(n.id.name);
    if (n.type === "VariableDeclaration") for (const d of n.declarations) {
      if (d.id.type === "Identifier") out.add(d.id.name);
      else if (d.id.type === "ObjectPattern") for (const p of d.id.properties) if (p.value && p.value.type === "Identifier") out.add(p.value.name);
      else if (d.id.type === "ArrayPattern") for (const e of d.id.elements) if (e && e.type === "Identifier") out.add(e.name);
    }
  }
  if (!withWindow) return out;
  // window.X = … / self.X = … / globalThis.X = … / root.X = … en cualquier nivel
  const src = readFileSync(join(ROOT, file), "utf8");
  for (const m of src.matchAll(/\b(?:window|self|globalThis|root)\.([A-Za-z_$][\w$]*)\s*=[^=]/g)) out.add(m[1]);
  return out;
}
// globales de una página vistos desde un archivo: los de los DEMÁS scripts de la página (los propios no, para que no-redeclare siga activo)
function pageGlobals(files, self, extra) {
  const g = { ...extra };
  const own = topNames(self, false);
  for (const f of files) for (const n of topNames(f, true)) if (!own.has(n) && (f !== self || !topNames(self, false).has(n))) g[n] = "writable";
  return g;
}
// index.html (orden de carga real) + plaquetext.js, que app3d inyecta perezosamente en la misma página.
const INDEX = ["imagery.js", "source-links.js", "dedupe.js", "app3d.js", "columns.js", "lamparas.js", "people.js", "mapui.js", "mejoras.js", "counter.js", "plaquetext.js"];
const P2D = ["dedupe.js", "2d/app.js", "counter.js"];
const UMD = { module: "readonly" }; // dedupe/counter/source-links/plaquetext se exportan también para node (typeof module)

export default [
  js.configs.recommended,
  {
    files: ["**/*.js"],
    languageOptions: { ecmaVersion: 2022, sourceType: "script", globals: { ...globals.browser, ...UMD } },
    rules: {
      // los nombres de primer nivel son la interfaz entre scripts: solo se exigen los locales
      "no-unused-vars": ["error", { vars: "local", args: "none", caughtErrors: "none" }],
      // catch vacío deliberado (localStorage/privado, navegadores viejos): permitido solo en catch
      "no-empty": ["error", { allowEmptyCatch: true }],
    },
  },
  ...INDEX.map((f) => ({ files: [f], languageOptions: { globals: pageGlobals(INDEX, f, { maplibregl: "readonly" }) } })),
  { files: ["2d/app.js"], languageOptions: { globals: pageGlobals(P2D, "2d/app.js", { L: "readonly" }) } },
  { files: ["plaquetext.js"], languageOptions: { globals: { require: "readonly" } } },
  { files: ["sw.js"], languageOptions: { globals: { ...globals.serviceworker } } },
];
