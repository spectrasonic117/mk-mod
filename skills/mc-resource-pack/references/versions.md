# pack.mcmeta y versiones (pack_format)

> Formato de pack.mcmeta, tabla de pack_format por versión y cambios 1.21.x → 26.x.
> Verificado contra minecraft.wiki (nov 2026). Java Edition.

Fuentes (minecraft.wiki): `Pack_format`, `Pack.mcmeta`, `Resource_pack`, `Tutorial:Creating_a_resource_pack`, `Model`, `Items_model_definition`, `Font`, `Font_definition`, `Sounds.json`, `Data_component_format`.

## 1. `pack.mcmeta`

Es el **único archivo obligatorio** del pack. Va en la **raíz** del pack
(raíz de la carpeta o raíz del `.zip`). Codificación UTF-8
(desde 1.19.3 se pueden escribir caracteres no-ASCII directamente, sin `\uXXXX`).

### 1.1. Formato moderno (1.21.9+ / 26.x): `min_format` / `max_format`

Desde la snapshot 25w31a (1.21.9) el formato de pack tiene **versiones mayor.menor**
(ej. `69.0`, `97.1`: la menor se incrementa con cambios compatibles).
`pack_format` pasó a ser **opcional** y los campos requeridos son:

```json
{
  "pack": {
    "description": "Mi pack v1.0",
    "min_format": [97, 1],
    "max_format": [97, 1]
  }
}
```

Reglas (página `Pack.mcmeta`):

- `min_format` / `max_format`: entero o lista de dos enteros `[mayor, menor]`.
  Un entero solo = esa versión mayor (ej. `84` ≡ `[84, 0]`).
  Como `max_format`, un entero solo significa "cualquier versión menor".
- `description`: string o componente de texto. Se muestra al pasar el cursor
  sobre el pack. Acepta códigos de formato (`§6`, etc.).
- Si el pack también debe funcionar en versiones **antiguas**
  (formato de recurso < 65 / datos < 82), `pack_format` sigue siendo
  **obligatorio**, y también `supported_formats` / `formats` en overlays
  (ver 1.2). Si solo apunta a versiones nuevas, esos campos **deben estar ausentes**.

Ejemplos por versión (ver tabla completa más abajo, "Tabla de pack_format"):

| Versión objetivo | `pack.mcmeta` moderno |
|---|---|
| 26.3 | `"min_format": [97, 1], "max_format": [97, 1]` (o `97`) |
| 26.2 | `"min_format": 88, "max_format": 88` |
| 26.1 – 26.1.2 | `"min_format": 84, "max_format": 84` |
| 1.21.9 – 1.21.10 | `"min_format": 69, "max_format": 69` |
| 1.21.11 | `"min_format": 75, "max_format": 75` |

### 1.2. Formato clásico (1.21 – 1.21.8 y anteriores): `pack_format`

Hasta 1.21.8 el campo era un único entero:

```json
{
  "pack": {
    "description": "Mi pack v1.0",
    "pack_format": 46
  }
}
```

Campo opcional de esa era (desde 1.20.2): `supported_formats` — rango de
formatos compatibles; podía ser un número (`18`), una lista (`[18, 46]`)
o un objeto (`{"min_inclusive": 18, "max_inclusive": 46}`).
**Si está presente, debe contener el valor de `pack_format`.**
Desde 1.21.9 `supported_formats` se eliminó (solo se conserva para
compatibilidad con versiones viejas).

Otros bloques opcionales de `pack.mcmeta` (página `Pack.mcmeta`):

- `language`: registra idiomas personalizados (ver `structure.md`, sección de idioma).
- `filter`: `{ "block": [ {"namespace": "<regex>", "path": "<regex>"} ] }`
  Filtra (oculta) archivos de packs cargados **debajo** del actual.
- `overlays`: `{ "entries": [ {"directory": "<dir>", "min_format": ..., "max_format": ...} ] }`
  Sub-packs aplicados por encima según la versión. El orden de la lista importa
  (el primero se aplica primero). En cada directorio overlay se ignoran
  `pack.mcmeta` y `pack.png`. En la era `pack_format`, el campo por overlay
  se llamaba `formats`.
- `features`: `{ "enabled": ["<feature-flag>"] }` (flags experimentales).

### 1.3. Tabla de `pack_format` de **recursos** (¡no confundir con la de datos!)

Fuente: sección "Resource pack format history" de `Pack_format`
(la wiki usa el **mismo** número para recursos y datos desde 1.20.5
aprox., pero las tablas son separadas; los valores de abajo son de recursos):

| `pack_format` | Versiones Java |
|---|---|
| 34 | 1.21 – 1.21.1 |
| 42 | 1.21.2 – 1.21.3 |
| 46 | 1.21.4 |
| 55 | 1.21.5 |
| 63 | 1.21.6 |
| 64 | 1.21.7 – 1.21.8 |
| 69.0 | 1.21.9 – 1.21.10 |
| 75.0 | 1.21.11 |
| 84.0 | 26.1 – 26.1.2 |
| 88.0 | 26.2 |
| 97.0 → **97.1** | 26.3 (snapshots → release; el juego pide **97.1**) |

Notas:

- Mojang cambió el esquema de versiones del juego en 2026: tras 1.21.11
  llegaron **26.1, 26.2, 26.3** ("26" = año 2026). Los `pack_format`
  correspondientes son 84.0, 88.0 y 97.1.
- Desde 25w31a (1.21.9) hay versión **menor** (`major.minor`): se sube la menor
  con cambios compatibles y la mayor con cambios rupturistas.
- Cambios relevantes por versión (columna "Significant/Breaking Changes"):
  - 46 (1.21.4): **nuevo formato de item models** (`assets/*/items/`),
    `overrides` eliminado, `hand_animation_on_swap`.
  - 55 (1.21.5): cambios en componentes de item models, `misc/enchanted_glint_entity.png`
    → `misc/enchanted_glint_armor.png`.
  - 63 (1.21.6): rotaciones de modelo ya no limitadas a múltiplos de 22.5° (en
    realidad aplicado desde 25w16a), `oversized_in_gui`, tipo especial `player_head`.
  - 64 (1.21.7–8): pack "perdido" en rc1 (sin cambios reales).
  - 69.0 (1.21.9–10): OpenGL 3.3 requerido; `chain` → `iron_chain`.
  - 75.0 (1.21.11): atlas `items` separado del atlas `blocks`
    (¡todas las texturas de un modelo de ítem deben venir del mismo atlas!),
    `mipmap_strategy`, rotación multi-eje en modelos, rotación Z en blockstates.
  - 84.0 (26.1): `transformation` por sub-modelo, tipo especial `end_cube`,
    shaders de ítems separados (`core/item`).
  - 88.0 (26.2): camas y carteles usan block models; atlas `minecraft:beds` eliminado.
  - 97.1 (26.3): paletas de trims movidas a `textures/palettes/`,
    `.mcmeta` de paleta requieren sección `palette` con `base_palette`.
- Cómo saber el formato que pide tu juego: comando `/version` o tecla F3+V.
- Si el número del pack es **mayor** que el soportado, el pack aparece como
  "incompatible" en la lista.

---

## 9. Cambios 1.21.x → 26.x relevantes para resource packs

1. **1.21.4 — rework de item models** (ver `items-models.md`): `assets/*/items/*.json` +
   componente `item_model`; `overrides` y `custom_model_data` entero eliminados;
   `custom_model_data` ahora `{floats, flags, strings, colors}`.
2. **Nuevo esquema de versiones "26.x"** (2026): 1.21.9/1.21.10 (formato 69.0)
   → 1.21.11 (75.0) → 26.1 (84.0) → 26.2 (88.0) → 26.3 (97.1).
   Los packs nuevos usan `min_format`/`max_format` (con menor, ej. `[97, 1]`).
3. **Atlas separado `items`** (1.21.11): las texturas de un modelo de ítem deben
   salir del mismo atlas; las de bloque, del atlas `blocks`.
4. **Modelos**: rotación libre (1.21.6+), multi-eje (1.21.11+), `transformation`
   por sub-modelo (26.1), `on_shelf` display (1.21.9), `oversized_in_gui`
   (1.21.6), `end_cube` especial (26.1); camas/carteles pasan a block models
   (26.2, atlas `beds` eliminado).
5. **Fuentes**: `size_overrides` opcional (1.21.6), Unifont 16.0.03 → 17.0.01
   (1.21.6 → 1.21.11), cobertura PUA.
6. **Sonidos**: categoría `ui` (1.21.6); variantes de sonido data-driven para
   lobos/gatos/cerdos/vacas/pollos (25w08a → 26.1); eventos nuevos puntuales
   (`entity/leashknot/break`, `item.underwater_saddle.equip`,
   `entity.zombie_horse.eat`, `weather.end_flash`…).
7. **Texturas/shaders**: `mipmap_strategy` + `alpha_cutoff_bias` en `.mcmeta`
   (1.21.11); shaders `core/item` y `core/text` separados (26.1); OpenGL 3.3
   mínimo (1.21.9); trims → `textures/palettes/` (26.3).
8. **Misceláneo**: `pack.png`/`pack.mcmeta` ignorados en overlays; `filter`
   disponible desde 1.19; `supported_formats` solo era 1.20.2–1.21.8.
