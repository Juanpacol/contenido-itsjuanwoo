// Huella de lo que entra al horneado de un video. Si cambia cualquiera de estos archivos,
// el horneado guardado en render/bake.json ya no corresponde y hay que hornear de nuevo.
// La misma lista está en tools/validar.py (ENTRADAS): si se cambia aquí, cambiarla allá.
import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

export const ENTRADAS = (slug) => [
  "tools/estudio/estudio.html",
  "tools/estudio/recetas/index.json",
  "tools/estudio/preferencias.json",
  `videos/${slug}/assets/paleta.json`,
  `videos/${slug}/estudio-seleccion.json`,
  `videos/${slug}/estudio-data-cortado.json`,
  `videos/${slug}/tarjetas.json`,
];

export function huella(root, slug) {
  const h = createHash("sha256");
  for (const f of ENTRADAS(slug)) {
    const p = join(root, f);
    h.update(f + "\0");
    h.update(existsSync(p) ? readFileSync(p) : "(no existe)");
    h.update("\0");
  }
  return h.digest("hex").slice(0, 16);
}
