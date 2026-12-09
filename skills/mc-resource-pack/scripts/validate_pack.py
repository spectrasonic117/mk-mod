#!/usr/bin/env python3
"""Valida un resource pack de Minecraft Java Edition (carpeta o .zip).

Uso:
    python3 validate_pack.py <ruta-del-pack> [--game-version 1.21.4] [--quiet]

Comprueba:
  - pack.mcmeta: existe, JSON válido, campos de formato correctos
  - Todos los .json / .mcmeta del pack parsean (sin trailing commas, sin claves duplicadas)
  - Nombres en minúsculas (aviso; hay excepciones vainilla como lol_US.json)
  - Texturas: solo .png, PNG real, dimensiones potencia de dos (aviso)
  - sounds.json: esquema correcto y .ogg referenciados existen (namespace propio)
  - fonts: proveedores válidos, texturas/referencias existen
  - models/ y items/: parent, texturas y modelos referenciados existen (namespace propio)
  - blockstates: modelos referenciados existen
  - lang: valores string

Código de salida: 0 sin errores (avisos permitidos), 1 con errores.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pack_formats import PACK_FORMATS, lookup  # noqa: E402

KNOWN_ITEM_MODEL_TYPES = {
    "model", "composite", "condition", "select", "range_dispatch",
    "empty", "special", "bundle/selected_item",
}
KNOWN_FONT_PROVIDERS = {"bitmap", "reference", "space", "ttf", "unihex"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".tga", ".gif", ".webp"}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.notes: list[str] = []

    def error(self, ctx: str, msg: str) -> None:
        self.errors.append(f"[{ctx}] {msg}")

    def warn(self, ctx: str, msg: str) -> None:
        self.warnings.append(f"[{ctx}] {msg}")

    def note(self, ctx: str, msg: str) -> None:
        self.notes.append(f"[{ctx}] {msg}")

    def print(self, quiet: bool = False) -> None:
        for e in self.errors:
            print(f"ERROR  {e}")
        for w in self.warnings:
            print(f"AVISO  {w}")
        if not quiet:
            for n in self.notes:
                print(f"nota   {n}")
        print(f"\nResumen: {len(self.errors)} error(es), {len(self.warnings)} aviso(s)")


# ---------------------------------------------------------------- carga

class Pack:
    """Pack cargado en memoria: rutas (con /) -> bytes. Soporta carpeta o zip."""

    def __init__(self, root: Path):
        self.root = root
        self.files: dict[str, bytes] = {}
        self.is_zip = False
        if root.is_file() and root.suffix == ".zip":
            self.is_zip = True
            with zipfile.ZipFile(root) as zf:
                for info in zf.infolist():
                    if info.is_dir():
                        continue
                    self.files[info.filename.replace("\\", "/")] = zf.read(info)
        elif root.is_dir():
            for p in root.rglob("*"):
                if p.is_file():
                    self.files[str(p.relative_to(root)).replace("\\", "/")] = p.read_bytes()
        else:
            raise SystemExit(f"ERROR: no existe {root}")

    def read_text(self, path: str) -> str | None:
        try:
            return self.files[path].decode("utf-8")
        except KeyError:
            return None
        except UnicodeDecodeError:
            return None


def load_json(pack: Pack, path: str, report: Report) -> object | None:
    """Parsea JSON de un archivo del pack detectando claves duplicadas."""
    data = pack.files.get(path)
    if data is None:
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        report.error(path, "no es UTF-8 válido")
        return None

    dupes: list[str] = []

    def hook(pairs):
        seen = {}
        for k, v in pairs:
            if k in seen:
                dupes.append(k)
            seen[k] = v
        return seen

    try:
        obj = json.loads(text, object_pairs_hook=hook)
    except json.JSONDecodeError as e:
        report.error(path, f"JSON inválido (línea {e.lineno}, col {e.colno}): {e.msg}")
        return None
    for k in dupes:
        report.error(path, f"clave duplicada en el mismo objeto: '{k}'")
    return obj


# ---------------------------------------------------------------- checks

def check_pack_mcmeta(pack: Pack, report: Report, game_version: str | None) -> None:
    ctx = "pack.mcmeta"
    if "pack.mcmeta" not in pack.files:
        nested = [p for p in pack.files if p.endswith("/pack.mcmeta")]
        if nested:
            report.error(ctx, f"está dentro de una subcarpeta ('{nested[0]}'); "
                              "en un .zip pack.mcmeta debe estar en la raíz "
                              "(comprime el CONTENIDO de la carpeta, no la carpeta misma)")
        else:
            report.error(ctx, "no existe en la raíz del pack (obligatorio)")
        return

    obj = load_json(pack, "pack.mcmeta", report)
    if not isinstance(obj, dict):
        return
    p = obj.get("pack")
    if not isinstance(p, dict):
        report.error(ctx, "falta el objeto 'pack'")
        return
    if "description" not in p:
        report.error(ctx, "falta 'pack.description'")
    elif not isinstance(p["description"], (str, dict)):
        report.error(ctx, "'description' debe ser string o componente de texto")

    has_pf = isinstance(p.get("pack_format"), int)
    has_minmax = "min_format" in p or "max_format" in p
    if not has_pf and not has_minmax:
        report.error(ctx, "falta el formato: 'pack_format' (≤1.21.8) o 'min_format'/'max_format' (≥1.21.9)")
    if has_pf:
        pf = p["pack_format"]
        if pf not in PACK_FORMATS:
            report.warn(ctx, f"pack_format {pf} no está en la tabla local; verificar en minecraft.wiki/w/Pack_format")
        else:
            report.note(ctx, f"pack_format {pf} → {PACK_FORMATS[pf][1]}–{PACK_FORMATS[pf][2]}")
    for k in ("min_format", "max_format"):
        if k in p:
            v = p[k]
            ok = (isinstance(v, int) or
                  (isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) for x in v)))
            if not ok:
                report.error(ctx, f"'{k}' debe ser entero o [mayor, menor]")

    if game_version:
        found = lookup(game_version)
        if found:
            target = found[0]
            minor = found[1][0]
            actual = None
            if has_minmax:
                v = p.get("min_format")
                actual = tuple(v) if isinstance(v, list) else (v, 0)
            elif has_pf:
                actual = (p["pack_format"], 0)
            if actual and actual != (target, int(minor or 0)):
                report.warn(ctx, f"el pack apunta a {actual} pero la versión objetivo "
                                 f"{game_version} pide formato {target}.{int(minor or 0)} "
                                 f"(puede aparecer como incompatible)")

    # tipos de bloques opcionales
    if "filter" in p and not isinstance(obj.get("filter"), dict):
        report.error(ctx, "'filter' debe ser objeto")
    if "overlays" in p:
        ov = obj.get("overlays")
        if not isinstance(ov, dict) or not isinstance(ov.get("entries"), list):
            report.error(ctx, "'overlays' debe ser {'entries': [...]}")


def check_names(pack: Pack, report: Report) -> None:
    for path in pack.files:
        for seg in path.split("/"):
            if seg != seg.lower():
                report.warn(path, f"nombre en mayúsculas '{seg}' (desde 1.11 todo debe ir en minúsculas; "
                                  "excepción: archivos lang que coincidan con vanilla, ej. lol_US.json)")
                break


def png_dimensions(data: bytes) -> tuple[int, int] | None:
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return w, h
    return None


def check_textures(pack: Pack, report: Report) -> None:
    for path, data in pack.files.items():
        if path == "pack.png" or "/textures/" in path or path.startswith("textures/"):
            ext = Path(path).suffix.lower()
            if ext == ".mcmeta":
                continue
            if ext not in IMAGE_EXTS:
                report.error(path, f"extensión '{ext}' no válida: las texturas deben ser .png")
                continue
            if ext != ".png":
                continue
            dims = png_dimensions(data)
            if dims is None:
                report.error(path, "no es un PNG válido (magic bytes)")
                continue
            w, h = dims
            if w != h and w > 0 and (h % w != 0):
                report.warn(path, f"dimensión {w}x{h} no cuadrada ni múltiplo; se estirará en el modelo "
                                  "(recomendado: potencias de dos, ej. 16x16)")
            elif w & (w - 1) or h & (h - 1):
                report.warn(path, f"dimensión {w}x{h} no es potencia de dos (recomendado 16/32/64...)")


def is_own_ns(path: str, own_namespaces: set[str]) -> str | None:
    """Si la referencia ('ns:ruta') apunta a un namespace del pack, devuelve el ns."""
    if ":" not in path:
        return None
    ns = path.split(":", 1)[0]
    return ns if ns in own_namespaces else None


def check_sounds(pack: Pack, report: Report, own_namespaces: set[str]) -> None:
    for path in pack.files:
        if not path.endswith("sounds.json"):
            continue
        ctx = path
        obj = load_json(pack, path, report)
        if not isinstance(obj, dict):
            continue
        ns = path.split("/")[1] if path.startswith("assets/") and path.count("/") >= 2 else None
        for event, spec in obj.items():
            if not isinstance(spec, dict) or not isinstance(spec.get("sounds"), list):
                report.error(ctx, f"evento '{event}': debe ser objeto con lista 'sounds'")
                continue
            if not spec["sounds"]:
                report.warn(ctx, f"evento '{event}': lista 'sounds' vacía")
            if "replace" in spec and not isinstance(spec["replace"], bool):
                report.error(ctx, f"evento '{event}': 'replace' debe ser booleano")
            for s in spec["sounds"]:
                if isinstance(s, str):
                    s = {"name": s}
                if not isinstance(s, dict) or not isinstance(s.get("name"), str):
                    report.error(ctx, f"evento '{event}': entrada sin 'name' válido")
                    continue
                name = s["name"]
                if name != name.lower() or " " in name:
                    report.error(ctx, f"evento '{event}': nombre '{name}' debe ir en minúsculas y sin espacios")
                if s.get("type", "file") not in ("file", "event"):
                    report.error(ctx, f"evento '{event}': 'type' debe ser 'file' o 'event'")
                for num in ("volume", "pitch"):
                    if num in s and (not isinstance(s[num], (int, float)) or s[num] <= 0):
                        report.error(ctx, f"evento '{event}': '{num}' debe ser > 0")
                if "weight" in s and (not isinstance(s["weight"], int) or s["weight"] < 1):
                    report.error(ctx, f"evento '{event}': 'weight' debe ser entero ≥ 1")
                if s.get("type", "file") != "file":
                    continue
                # ¿existe el .ogg?
                ref_ns = name.split(":", 1)[0] if ":" in name else "minecraft"
                rel = name.split(":", 1)[1] if ":" in name else name
                ogg = f"assets/{ref_ns}/sounds/{rel}.ogg"
                if ref_ns in own_namespaces:
                    if ogg not in pack.files:
                        report.error(ctx, f"evento '{event}': falta el archivo {ogg}")
                elif ogg not in pack.files:
                    report.note(ctx, f"evento '{event}': {ogg} no está en el pack "
                                     "(se asume que lo provee vanilla u otro pack cargado; "
                                     "solo es error si el evento es nuevo y es tuyo)")


def check_fonts(pack: Pack, report: Report, own_namespaces: set[str]) -> None:
    for path in pack.files:
        if "/font/" not in path or not path.endswith(".json"):
            continue
        ctx = path
        obj = load_json(pack, path, report)
        if not isinstance(obj, dict):
            continue
        providers = obj.get("providers")
        if not isinstance(providers, list) or not providers:
            report.error(ctx, "falta lista 'providers' no vacía")
            continue
        for i, prov in enumerate(providers):
            if not isinstance(prov, dict):
                report.error(ctx, f"providers[{i}] debe ser objeto")
                continue
            ptype = str(prov.get("type", "")).split(":")[-1]
            if ptype not in KNOWN_FONT_PROVIDERS:
                report.warn(ctx, f"providers[{i}]: tipo '{prov.get('type')}' desconocido "
                                 "(¿versión más nueva? verificar en minecraft.wiki/w/Font)")
                continue
            if ptype == "bitmap":
                f = prov.get("file")
                if not isinstance(f, str):
                    report.error(ctx, f"providers[{i}] bitmap: falta 'file'")
                else:
                    fns = is_own_ns(f, own_namespaces)
                    if fns:
                        rel = f.split(":", 1)[1]
                        if f"assets/{fns}/textures/{rel}" not in pack.files:
                            report.error(ctx, f"providers[{i}] bitmap: falta assets/{fns}/textures/{rel}")
                chars = prov.get("chars")
                if not isinstance(chars, list) or not chars or not all(isinstance(c, str) for c in chars):
                    report.error(ctx, f"providers[{i}] bitmap: 'chars' debe ser lista de strings (una por fila)")
                if not isinstance(prov.get("height"), int):
                    report.warn(ctx, f"providers[{i}] bitmap: falta 'height' (default 8)")
                if not isinstance(prov.get("ascent"), int):
                    report.warn(ctx, f"providers[{i}] bitmap: falta 'ascent' (vainilla usa 7 con height 8)")
            elif ptype == "reference":
                rid = prov.get("id")
                if not isinstance(rid, str):
                    report.error(ctx, f"providers[{i}] reference: falta 'id'")
                else:
                    rns = is_own_ns(rid, own_namespaces)
                    if rns:
                        rel = rid.split(":", 1)[1]
                        if f"assets/{rns}/font/{rel}.json" not in pack.files:
                            report.error(ctx, f"providers[{i}] reference: falta assets/{rns}/font/{rel}.json")
            elif ptype == "space":
                if not isinstance(prov.get("advances"), dict):
                    report.error(ctx, f"providers[{i}] space: falta objeto 'advances'")


def check_models(pack: Pack, report: Report, own_namespaces: set[str]) -> None:
    for path in pack.files:
        if not path.endswith(".json") or path.endswith(".mcmeta"):
            continue
        parts = path.split("/")
        if len(parts) < 4 or parts[0] != "assets" or parts[2] not in ("models", "items", "blockstates"):
            continue
        ctx = path
        obj = load_json(pack, path, report)
        if not isinstance(obj, dict):
            continue
        ns = parts[1]

        def check_model_ref(ref: str, why: str) -> None:
            if not isinstance(ref, str) or ":" not in ref:
                return
            rns = is_own_ns(ref, own_namespaces)
            if rns:
                rel = ref.split(":", 1)[1]
                if f"assets/{rns}/models/{rel}.json" not in pack.files:
                    report.error(ctx, f"{why}: falta assets/{rns}/models/{rel}.json")

        def check_texture_ref(ref: str) -> None:
            if not isinstance(ref, str) or ":" not in ref:
                return
            rns = is_own_ns(ref, own_namespaces)
            if rns:
                rel = ref.split(":", 1)[1]
                if f"assets/{rns}/textures/{rel}.png" not in pack.files:
                    report.error(ctx, f"textura referenciada no existe: assets/{rns}/textures/{rel}.png")

        def walk_item_model(m: object, why: str) -> None:
            if not isinstance(m, dict):
                report.error(ctx, f"{why}: debe ser objeto")
                return
            t = str(m.get("type", "")).split(":")[-1]
            if t not in KNOWN_ITEM_MODEL_TYPES:
                report.warn(ctx, f"{why}: tipo '{m.get('type')}' desconocido "
                                 "(¿de una versión más nueva? verificar en minecraft.wiki/w/Items_model_definition)")
                return
            if t == "model":
                check_model_ref(m.get("model", ""), why)
                for tint in m.get("tints", []) or []:
                    if isinstance(tint, dict) and tint.get("type", "").split(":")[-1] == "custom_model_data":
                        pass  # colors se suministra por comando, no hay nada que validar aquí
            elif t == "composite":
                for j, sub in enumerate(m.get("models", []) or []):
                    walk_item_model(sub, f"{why}.models[{j}]")
            elif t == "condition":
                for k in ("on_true", "on_false"):
                    if k in m:
                        walk_item_model(m[k], f"{why}.{k}")
            elif t == "select":
                for j, case in enumerate(m.get("cases", []) or []):
                    if isinstance(case, dict) and "model" in case:
                        walk_item_model(case["model"], f"{why}.cases[{j}]")
                    else:
                        report.error(ctx, f"{why}.cases[{j}] sin 'model'")
                if "fallback" in m:
                    walk_item_model(m["fallback"], f"{why}.fallback")
                else:
                    report.warn(ctx, f"{why}: 'select' sin 'fallback' → muestra el modelo de error "
                                     "cuando ninguna case coincide")
            elif t == "range_dispatch":
                for j, e in enumerate(m.get("entries", []) or []):
                    if isinstance(e, dict) and "model" in e:
                        walk_item_model(e["model"], f"{why}.entries[{j}]")
                    else:
                        report.error(ctx, f"{why}.entries[{j}] sin 'model'")
                if "fallback" not in m:
                    report.warn(ctx, f"{why}: 'range_dispatch' sin 'fallback'")

        if parts[2] == "blockstates":
            variants = obj.get("variants")
            if isinstance(variants, dict):
                for v, spec in variants.items():
                    specs = spec if isinstance(spec, list) else [spec]
                    for s in specs:
                        if isinstance(s, dict) and "model" in s:
                            check_model_ref(s["model"], f"variants['{v}']")
            multipart = obj.get("multipart")
            if isinstance(multipart, list):
                for j, part in enumerate(multipart):
                    apply = part.get("apply") if isinstance(part, dict) else None
                    specs = apply if isinstance(apply, list) else ([apply] if apply else [])
                    for s in specs:
                        if isinstance(s, dict) and "model" in s:
                            check_model_ref(s["model"], f"multipart[{j}]")

        elif parts[2] == "items":
            # definición de item model (1.21.4+)
            if "model" not in obj:
                report.error(ctx, "falta el objeto 'model'")
            else:
                walk_item_model(obj["model"], "model")

        elif parts[2] == "models":
            parent = obj.get("parent")
            if isinstance(parent, str):
                check_model_ref(parent, "parent")
            textures = obj.get("textures")
            if isinstance(textures, dict):
                for var, ref in textures.items():
                    if isinstance(ref, str):
                        check_texture_ref(ref)
            elements = obj.get("elements")
            if isinstance(elements, list):
                for j, el in enumerate(elements):
                    if not isinstance(el, dict):
                        report.error(ctx, f"elements[{j}] debe ser objeto")
                        continue
                    for coord in ("from", "to"):
                        c = el.get(coord)
                        if not (isinstance(c, list) and len(c) == 3 and all(isinstance(n, (int, float)) for n in c)):
                            report.error(ctx, f"elements[{j}].{coord} debe ser [x,y,z]")
                    faces = el.get("faces")
                    if isinstance(faces, dict):
                        for face, fspec in faces.items():
                            if isinstance(fspec, dict) and isinstance(fspec.get("texture"), str):
                                tref = fspec["texture"]
                                if not tref.startswith("#"):
                                    check_texture_ref(tref)
        del ns


def check_lang(pack: Pack, report: Report) -> None:
    for path in pack.files:
        if "/lang/" not in path or not path.endswith(".json"):
            continue
        obj = load_json(pack, path, report)
        if obj is None:
            continue
        if not isinstance(obj, dict):
            report.error(path, "debe ser un objeto JSON plano clave→texto")
            continue
        for k, v in obj.items():
            if not isinstance(v, str):
                report.error(path, f"valor de '{k}' debe ser string")
            if "%" in v and v.count("%") != v.count("%%"):
                # cuenta placeholders %s / %1$s — comprobación ligera
                import re
                if re.search(r"%(?!%|\d+\$s|s)", v):
                    report.warn(path, f"'{k}': '%' raro en el texto (escapa como '%%' si es literal)")


def check_lang_names(pack: Pack, report: Report) -> None:
    for path in pack.files:
        if "/lang/" in path:
            name = path.rsplit("/", 1)[-1]
            if name != name.lower() and name != "lol_US.json":
                report.warn(path, "nombre de archivo lang en mayúsculas (los códigos habituales son minúsculas: en_us.json, es_es.json)")


# ---------------------------------------------------------------- main

def validate(root: Path, game_version: str | None) -> Report:
    report = Report()
    try:
        pack = Pack(root)
    except zipfile.BadZipFile:
        report.error(str(root), "el .zip está corrupto o no es un zip")
        return report

    if not pack.files:
        report.error(str(root), "el pack está vacío")
        return report

    own_ns = {p.split("/")[1] for p in pack.files
              if p.startswith("assets/") and p.count("/") >= 2}

    check_pack_mcmeta(pack, report, game_version)
    check_names(pack, report)
    check_textures(pack, report)
    check_sounds(pack, report, own_ns)
    check_fonts(pack, report, own_ns)
    check_models(pack, report, own_ns)
    check_lang(pack, report)
    check_lang_names(pack, report)

    # todos los .json/.mcmeta restantes deben parsear
    known = {"pack.mcmeta"}
    for path in pack.files:
        if path.endswith(".json") or path.endswith(".mcmeta"):
            if path not in known and "/models/" not in path and "/items/" not in path \
               and "/blockstates/" not in path and "/font/" not in path \
               and not path.endswith("sounds.json") and "/lang/" not in path:
                load_json(pack, path, report)
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Valida un resource pack de Minecraft Java")
    ap.add_argument("pack", help="Carpeta o .zip del pack")
    ap.add_argument("--game-version", default=None,
                    help="Versión objetivo para cross-check del formato (ej. 1.21.4, 26.3)")
    ap.add_argument("--quiet", action="store_true", help="Oculta las notas")
    args = ap.parse_args()

    if args.game_version and not lookup(args.game_version):
        print(f"AVISO: no conozco el formato de {args.game_version}; "
              "verifica la tabla en minecraft.wiki/w/Pack_format\n", file=sys.stderr)

    report = validate(Path(args.pack), args.game_version)
    report.print(quiet=args.quiet)
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
