#!/usr/bin/env python3
"""Ingesta de gráficos reutilizables en assets/graficos/."""

from __future__ import annotations

import argparse
import json
import re
import site
import sys
from collections import deque
from pathlib import Path

RAIZ_REPO = Path(__file__).resolve().parent.parent
DIR_GRAFICOS = RAIZ_REPO / "assets" / "graficos"
RUTA_INDEX = DIR_GRAFICOS / "index.json"

TIPOS_VALIDOS = ("mascota", "icono", "captura", "diagrama")
EXTENSIONES_VALIDAS = {".png", ".jpg", ".jpeg", ".webp"}
PATRON_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _importar_pillow():
    """Importa Pillow, habilitando user site-packages si se ejecutó con python3 -I."""
    try:
        from PIL import Image  # type: ignore
        return Image
    except ModuleNotFoundError:
        user_site = site.getusersitepackages()
        if user_site and user_site not in sys.path:
            sys.path.append(user_site)
        try:
            from PIL import Image  # type: ignore
            return Image
        except ModuleNotFoundError as exc:
            raise SystemExit(
                "Error: se requiere Pillow (PIL) instalado en Python 3."
            ) from exc


def validar_id(grafico_id: str) -> str:
    if not PATRON_ID.match(grafico_id):
        raise SystemExit(
            f"Error: id inválido '{grafico_id}'. "
            "Usa solo minúsculas, números y guiones (ej. mascota-mago)."
        )
    return grafico_id


def validar_destino_dentro_de_graficos(ruta: Path) -> Path:
    destino = ruta.resolve()
    base = DIR_GRAFICOS.resolve()
    if destino != base and base not in destino.parents:
        raise SystemExit(f"Error: ruta fuera de assets/graficos: {ruta}")
    return destino


def _distancia_color(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> int:
    return max(abs(c1[0] - c2[0]), abs(c1[1] - c2[1]), abs(c1[2] - c2[2]))


def quitar_fondo_bordes(imagen, tolerancia: int = 24):
    """Vuelve transparente el color de las esquinas usando flood fill desde los bordes."""
    img = imagen.convert("RGBA")
    ancho, alto = img.size
    pixeles = img.load()

    esquinas = [
        pixeles[0, 0],
        pixeles[ancho - 1, 0],
        pixeles[0, alto - 1],
        pixeles[ancho - 1, alto - 1],
    ]
    colores_fondo = [c[:3] for c in esquinas if c[3] > 0]
    if not colores_fondo:
        bbox = img.getbbox()
        return img.crop(bbox) if bbox else img

    def es_fondo(rgba: tuple[int, int, int, int]) -> bool:
        if rgba[3] == 0:
            return True
        rgb = rgba[:3]
        return any(_distancia_color(rgb, ref) <= tolerancia for ref in colores_fondo)

    visitado = [[False] * ancho for _ in range(alto)]
    cola: deque[tuple[int, int]] = deque()

    for x in range(ancho):
        for y in (0, alto - 1):
            if not visitado[y][x] and es_fondo(pixeles[x, y]):
                visitado[y][x] = True
                cola.append((x, y))
    for y in range(alto):
        for x in (0, ancho - 1):
            if not visitado[y][x] and es_fondo(pixeles[x, y]):
                visitado[y][x] = True
                cola.append((x, y))

    while cola:
        x, y = cola.popleft()
        pixeles[x, y] = (0, 0, 0, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < ancho and 0 <= ny < alto and not visitado[ny][nx]:
                if es_fondo(pixeles[nx, ny]):
                    visitado[ny][nx] = True
                    cola.append((nx, ny))

    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    return img


def tiene_transparencia(imagen) -> bool:
    if imagen.mode in ("RGBA", "LA") or "transparency" in imagen.info:
        alfa = imagen.convert("RGBA").getchannel("A")
        min_a, _ = alfa.getextrema()
        return min_a < 255
    return False


def cargar_index() -> list[dict]:
    if not RUTA_INDEX.exists():
        return []
    with RUTA_INDEX.open("r", encoding="utf-8") as fh:
        datos = json.load(fh)
    if not isinstance(datos, list):
        raise SystemExit("Error: assets/graficos/index.json debe ser una lista JSON.")
    return datos


def guardar_index(entradas: list[dict]) -> None:
    validar_destino_dentro_de_graficos(RUTA_INDEX)
    with RUTA_INDEX.open("w", encoding="utf-8") as fh:
        json.dump(entradas, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ingesta un gráfico en assets/graficos/ y actualiza index.json."
    )
    parser.add_argument("imagen", help="Ruta de la imagen de entrada (png, jpg o webp).")
    parser.add_argument("--id", required=True, dest="grafico_id", help="Identificador único (kebab-case).")
    parser.add_argument("--tipo", required=True, choices=TIPOS_VALIDOS, help="Tipo de gráfico.")
    parser.add_argument("--pixel", action="store_true", help="Guarda también <id>-x4.png escalado x4 con NEAREST.")
    parser.add_argument(
        "--quitar-fondo",
        action="store_true",
        help="Vuelve transparente el fondo desde los bordes (flood fill) y recorta.",
    )
    parser.add_argument(
        "--tolerancia",
        type=int,
        default=24,
        help="Tolerancia por canal RGB para --quitar-fondo (por defecto: 24).",
    )
    parser.add_argument("--etiquetas", default="", help="Etiquetas separadas por coma (ej. mascota,claude).")
    parser.add_argument("--fuente", default="", help="Origen o fuente del gráfico.")
    parser.add_argument("--licencia", default="", help="Licencia o estado de derechos.")
    parser.add_argument("--reemplazar", action="store_true", help="Permite sobreescribir un gráfico existente.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)

    grafico_id = validar_id(args.grafico_id)
    ruta_entrada = Path(args.imagen)
    if not ruta_entrada.is_file():
        raise SystemExit(f"Error: no existe el archivo de entrada: {ruta_entrada}")
    if ruta_entrada.suffix.lower() not in EXTENSIONES_VALIDAS:
        raise SystemExit(
            f"Error: formato no permitido '{ruta_entrada.suffix}'. "
            "Solo se aceptan png, jpg, jpeg o webp."
        )

    DIR_GRAFICOS.mkdir(parents=True, exist_ok=True)
    ruta_salida = validar_destino_dentro_de_graficos(DIR_GRAFICOS / f"{grafico_id}.png")
    ruta_x4 = validar_destino_dentro_de_graficos(DIR_GRAFICOS / f"{grafico_id}-x4.png")
    ruta_mini = validar_destino_dentro_de_graficos(DIR_GRAFICOS / f"{grafico_id}-mini.png")

    entradas = cargar_index()
    existe_en_index = any(item.get("id") == grafico_id for item in entradas)
    if (ruta_salida.exists() or existe_en_index) and not args.reemplazar:
        raise SystemExit(
            f"Error: el gráfico '{grafico_id}' ya existe. Usa --reemplazar para sobreescribir."
        )

    Image = _importar_pillow()
    with Image.open(ruta_entrada) as img_orig:
        formato = (img_orig.format or "").upper()
        if formato not in {"PNG", "JPEG", "WEBP"}:
            raise SystemExit(f"Error: formato de imagen no soportado: {formato}")
        img = img_orig.convert("RGBA")

    if args.quitar_fondo:
        img = quitar_fondo_bordes(img, tolerancia=args.tolerancia)

    img.save(ruta_salida, format="PNG")

    if args.pixel:
        filtro_nearest = Image.Resampling.NEAREST if hasattr(Image, "Resampling") else Image.NEAREST
        img_x4 = img.resize((img.width * 4, img.height * 4), resample=filtro_nearest)
        img_x4.save(ruta_x4, format="PNG")

    ancho_mini = 128
    alto_mini = max(1, round(img.height * (ancho_mini / img.width)))
    if args.pixel:
        filtro_mini = Image.Resampling.NEAREST if hasattr(Image, "Resampling") else Image.NEAREST
    else:
        filtro_mini = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
    img_mini = img.resize((ancho_mini, alto_mini), resample=filtro_mini)
    img_mini.save(ruta_mini, format="PNG")

    etiquetas = [e.strip() for e in args.etiquetas.split(",") if e.strip()]
    nueva_entrada = {
        "id": grafico_id,
        "archivo": f"{grafico_id}.png",
        "tipo": args.tipo,
        "etiquetas": etiquetas,
        "transparente": tiene_transparencia(img),
        "pixel": bool(args.pixel),
        "fuente": args.fuente,
        "licencia": args.licencia,
        "ancho": img.width,
        "alto": img.height,
    }

    entradas = [item for item in entradas if item.get("id") != grafico_id]
    entradas.append(nueva_entrada)
    entradas.sort(key=lambda item: item.get("id", ""))
    guardar_index(entradas)

    print(f"OK: {grafico_id} guardado en {ruta_salida.relative_to(RAIZ_REPO)} ({img.width}x{img.height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
