// Huella de lo que entra al horneado de un video. Si cambia cualquiera de estos archivos,
// el horneado guardado en render/bake.json ya no corresponde y hay que hornear de nuevo.
// tools/validar.py usa esta misma función. Del Estudio entran todos sus módulos (*.js) y el catálogo, salvo el panel y los cortes, que no cambian lo horneado.
import { createHash } from "node:crypto";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";

const MODULOS = (root) => {
  const dir = join(root, "tools/estudio");
  return existsSync(dir) ? readdirSync(dir).filter((f) => f.endsWith(".js") && !["panel.js", "cortes.js", "hornear.js", "subir.js", "linea.js", "marco.js", "referencias.js", "chat.js"].includes(f)).sort().map((f) => `tools/estudio/${f}`) : [];
};

export const ENTRADAS = (slug, root = process.cwd()) => [
  "tools/estudio/estudio.html",
  "tools/estudio/catalogo.json",
  ...MODULOS(root),
  "tools/estudio/recetas/index.json",
  "tools/estudio/preferencias.json",
  `videos/${slug}/assets/paleta.json`,
  `videos/${slug}/estudio-seleccion.json`,
  `videos/${slug}/estudio-data-cortado.json`,
  `videos/${slug}/tarjetas.json`,
  `videos/${slug}/recortes/index.json`,
  `videos/${slug}/recursos.json`,
  `videos/${slug}/assets/graficos/index.json`,
];

export function huella(root, slug) {
  const h = createHash("sha256");
  for (const f of ENTRADAS(slug, root)) {
    const p = join(root, f);
    h.update(f + "\0");
    h.update(existsSync(p) ? readFileSync(p) : "(no existe)");
    h.update("\0");
  }
  return h.digest("hex").slice(0, 16);
}
