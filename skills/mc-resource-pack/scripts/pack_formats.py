"""Tabla de pack_format de Minecraft Java Edition (resource packs).

Fuente de verdad: tabla "Resource pack format history" de la página
`Pack_format` de minecraft.wiki (verificada nov 2026).

Reglas clave:
- Hasta 1.21.8 el pack.mcmeta usa `pack_format` (entero).
- Desde 1.21.9 usa `min_format` / `max_format` con versión mayor.menor
  (ej. [97, 1]); `pack_format` solo si además debe funcionar en ≤1.21.8.

Estructura de cada entrada:
    major -> (minor, version_min, version_max, moderno)
`modern` indica que el mcmeta debe usar min_format/max_format.
"""

PACK_FORMATS: dict[int, tuple[float | None, str, str, bool]] = {
    # --- era pack_format clásica (≤ 1.21.8) ---
    34: (None, "1.21", "1.21.1", False),
    42: (None, "1.21.2", "1.21.3", False),
    46: (None, "1.21.4", "1.21.4", False),
    55: (None, "1.21.5", "1.21.5", False),
    63: (None, "1.21.6", "1.21.6", False),
    64: (None, "1.21.7", "1.21.8", False),
    # --- era min_format/max_format (≥ 1.21.9) ---
    69: (0.0, "1.21.9", "1.21.10", True),
    75: (0.0, "1.21.11", "1.21.11", True),
    84: (0.0, "26.1", "26.1.2", True),
    88: (0.0, "26.2", "26.2", True),
    97: (1.0, "26.3", "26.3", True),
}

# Versión por defecto al crear un pack nuevo (la más reciente verificada)
DEFAULT_GAME_VERSION = "26.3"


def lookup(version: str) -> tuple[int, tuple[float | None, str, str, bool]] | None:
    """Busca el formato para una versión tipo '1.21.4' o '26.3'.

    Usa comparación lexicográfica por segmentos numéricos ('1.21.10' > '1.21.9').
    """
    def key(v: str) -> tuple[int, ...]:
        return tuple(int(p) for p in v.split("."))

    target = key(version)
    best = None
    for major, (_minor, vmin, vmax, _mod) in PACK_FORMATS.items():
        if key(vmin) <= target <= key(vmax):
            best = (major, PACK_FORMATS[major])
            break
    return best


def mcmeta_fields(fmt: int) -> dict:
    """Devuelve los campos de formato para pack.mcmeta según la era."""
    minor, _vmin, _vmax, modern = PACK_FORMATS[fmt]
    if modern:
        value = [fmt, int(minor or 0)]
        return {"min_format": value, "max_format": value}
    return {"pack_format": fmt}


def describe(fmt: int) -> str:
    entry = PACK_FORMATS.get(fmt)
    if not entry:
        return f"pack_format {fmt} (no está en la tabla local; verificar en minecraft.wiki/w/Pack_format)"
    minor, vmin, vmax, modern = entry
    era = "min_format/max_format" if modern else "pack_format"
    range_txt = vmin if vmin == vmax else f"{vmin}–{vmax}"
    return f"formato {fmt}{('.' + str(int(minor))) if minor else ''} → Minecraft {range_txt} [{era}]"
