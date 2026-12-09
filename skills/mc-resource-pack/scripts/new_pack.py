#!/usr/bin/env python3
"""Crea la estructura base de un resource pack de Minecraft Java Edition.

Uso:
    python3 new_pack.py <nombre> [--game-version 1.21.4] [--namespace mi_ns] [--output DIR]
    python3 new_pack.py <nombre> --format 46          # forzar pack_format directo

Ejemplos:
    python3 new_pack.py mi-pack                       # target 26.3 (por defecto)
    python3 new_pack.py rp-tienda --game-version 1.21.4

Crea:
    <nombre>/
      pack.mcmeta                 (formato según la versión: pack_format o min/max_format)
      pack.png                    (icono placeholder 64x64)
      assets/<namespace>/
        textures/{block,item,entity,gui,font}/
        models/{block,item}/
        items/                    (definiciones de modelo de ítem, 1.21.4+)
        blockstates/ sounds/ fonts/ lang/ particles/

No sobreescribe un pack existente a menos que se pase --force.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack_formats import DEFAULT_GAME_VERSION, describe, lookup, mcmeta_fields  # noqa: E402

SUBFOLDERS = [
    "textures/block",
    "textures/item",
    "textures/entity",
    "textures/gui",
    "textures/font",
    "models/block",
    "models/item",
    "items",          # definiciones de item model (1.21.4+)
    "blockstates",
    "sounds",
    "fonts",
    "lang",
    "particles",
]


def make_placeholder_png(path: Path, size: int = 64) -> None:
    """Genera un PNG mínimo (gris con alfa) sin dependencias externas."""

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    raw = b"".join(b"\x00" + b"\x80\x80\x80\xff" * size for _ in range(size))
    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )
    path.write_bytes(png)


def main() -> int:
    ap = argparse.ArgumentParser(description="Crea la estructura de un resource pack de Minecraft Java")
    ap.add_argument("name", help="Nombre de la carpeta del pack")
    ap.add_argument("--game-version", default=DEFAULT_GAME_VERSION,
                    help=f"Versión objetivo, ej. 1.21.4 o 26.3 (por defecto {DEFAULT_GAME_VERSION})")
    ap.add_argument("--format", type=int, default=None,
                    help="Forzar el formato numérico en lugar de derivarlo de --game-version")
    ap.add_argument("--namespace", default=None,
                    help="Namespace propio (por defecto: nombre del pack normalizado)")
    ap.add_argument("--output", default=".", help="Directorio donde crear el pack")
    ap.add_argument("--force", action="store_true", help="Permite pack.mcmeta existente")
    args = ap.parse_args()

    if args.format is not None:
        fmt = args.format
        if fmt not in __import__("pack_formats").PACK_FORMATS:
            print(f"AVISO: formato {fmt} no está en la tabla local; verifica en minecraft.wiki/w/Pack_format",
                  file=sys.stderr)
    else:
        found = lookup(args.game_version)
        if not found:
            print(f"ERROR: no conozco el formato para {args.game_version}. "
                  f"Usa --format o verifica la tabla en minecraft.wiki/w/Pack_format", file=sys.stderr)
            return 1
        fmt = found[0]

    root = Path(args.output) / args.name
    ns = args.namespace or "".join(c for c in args.name.lower() if c.isalnum() or c == "_")

    if (root / "pack.mcmeta").exists() and not args.force:
        print(f"ERROR: ya existe pack.mcmeta en {root} (usa --force para regenerarlo)", file=sys.stderr)
        return 1

    root.mkdir(parents=True, exist_ok=True)

    mcmeta = {
        "pack": {
            "description": f"{args.name}",
            **mcmeta_fields(fmt),
        }
    }
    (root / "pack.mcmeta").write_text(
        json.dumps(mcmeta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    assets = root / "assets" / ns
    for sub in SUBFOLDERS:
        (assets / sub).mkdir(parents=True, exist_ok=True)

    icon = root / "pack.png"
    if not icon.exists():
        make_placeholder_png(icon)

    print(f"Pack creado: {root}")
    print(f"  pack.mcmeta : {describe(fmt)}")
    print(f"  namespace   : {ns}")
    print("Siguiente paso: añade contenido (ver references/ en la skill) y valida con validate_pack.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
