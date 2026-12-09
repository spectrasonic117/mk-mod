# Plantillas (templates)

Archivos JSON listos para copiar y adaptar. **No llevan comentarios** (el juego exige JSON válido).

| Archivo | Copiar como | Qué es |
|---|---|---|
| `pack.mcmeta-26.3.json` | `pack.mcmeta` | Formato moderno `min_format`/`max_format` (26.x) |
| `pack.mcmeta-1.21.4.json` | `pack.mcmeta` | Formato clásico `pack_format` (≤ 1.21.8) |
| `item-definition.json` | `assets/<ns>/items/<id>.json` | Definición de modelo de ítem (1.21.4+) |
| `item-model.json` | `assets/<ns>/models/item/<id>.json` | Modelo plano con `parent: item/generated` |
| `item-variants-select.json` | `assets/<ns>/items/<id>.json` | Variantes por `custom_model_data` strings |
| `item-damage-range.json` | `assets/<ns>/items/<id>.json` | Modelo que cambia con el desgaste |
| `sounds.json` | `assets/minecraft/sounds.json` (eventos vainilla) o `assets/<ns>/sounds.json` (eventos propios) | Eventos de sonido |
| `font-bitmap.json` | `assets/<ns>/font/<name>.json` | Glifo/imagen con caracteres especiales (PUA) |
| `lang-es_es.json` | `assets/<ns>/lang/es_es.json` | Traducciones de items/claves |
| `blockstate-simple.json` | `assets/<ns>/blockstates/<id>.json` | Blockstate con un modelo |
| `model-cube-all.json` | `assets/<ns>/models/block/<id>.json` | Modelo de bloque sólido texturizado |

Recuerda: texturas en `assets/<ns>/textures/...` (PNG), sonidos en `assets/<ns>/sounds/...` (.ogg Vorbis).

**Regla del namespace en `sounds.json`**: las claves de evento no llevan `ns:` — lo da la carpeta. Si tocas un evento vainilla (`entity.player.hurt`), el archivo va en `assets/minecraft/sounds.json`; si defines eventos tuyos (`musica.tema` → `mipack:musica.tema`), en `assets/<tu_ns>/sounds.json`.

Tras copiar, valida con `scripts/validate_pack.py <pack>`.
