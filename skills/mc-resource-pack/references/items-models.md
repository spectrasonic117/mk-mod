# Ítems y modelos (1.21.4+)

> Definiciones de modelo de ítem, custom_model_data moderno, modelos crudos y blockstates.
> Verificado contra minecraft.wiki (nov 2026). Java Edition.

Fuentes (minecraft.wiki): `Pack_format`, `Pack.mcmeta`, `Resource_pack`, `Tutorial:Creating_a_resource_pack`, `Model`, `Items_model_definition`, `Font`, `Font_definition`, `Sounds.json`, `Data_component_format`.

## 3. Ítems y modelos (el cambio grande de 1.21.4)

Fuentes: `Items_model_definition`, `Model`, `Data_component_format`.

### 3.1. Qué cambió en 1.21.4 (snapshot 24w45a)

- Nuevo sistema **data-driven**: cada ítem usa una **definición de item model**
  en `assets/<namespace>/items/<id>.json`.
- Qué definición usa un ítem lo dice el componente **`minecraft:item_model`**
  (llegó en 1.21.2, maduró en 1.21.4). Por defecto apunta a la definición con
  su mismo id. Se cambia con comandos (útil para testear):
  `/give @s netherite_sword[item_model="minecraft:diamond_sword"]`
- La vieja sección **`overrides`** de `models/item/*.json` se **eliminó**.
  Los viejos `models/item/*.json` que solo redirigían a un modelo de bloque
  también se eliminaron del juego vainilla.
- Las carpetas `models/item` y `models/block` son ya **solo organizativas**:
  cualquier modelo puede usarse en cualquier contexto (algunas propiedades
  solo afectan a terreno o a ítems).
- `custom_model_data` cambió de **un entero** a un **objeto**
  `{floats, flags, strings, colors}` (ver "Ejemplo 2" más abajo).

### 3.2. Definición de item model (`assets/<ns>/items/*.json`)

Esquema raíz:

```json
{
  "hand_animation_on_swap": true,   // opcional, default true (desde 1.21.4)
  "oversized_in_gui": false,        // opcional, default false (desde 1.21.6; permite salir del slot)
  "swap_animation_scale": 1.0,      // opcional (desde 1.21.11)
  "model": { <objeto item-model> }
}
```

Un **objeto item-model** tiene `type` + campos según tipo, y (desde 26.1)
`transformation` opcional. Tipos (`minecraft:`):

| `type` | Qué hace |
|---|---|
| `model` | Renderiza un modelo de `models/` (campo `model`, tintes `tints[]` opcionales) |
| `composite` | Renderiza varios sub-modelos (`models[]`) en el mismo espacio |
| `condition` | Elige `on_true` / `on_false` según propiedad booleana (`property`) |
| `select` | Elige de `cases[]` (`when` + `model`) según propiedad discreta; `fallback` si nada coincide (¡sin `fallback` sale el modelo de error!) |
| `range_dispatch` | Elige la última `entries[]` con `threshold` ≤ valor (propiedad numérica); `scale` multiplica; `fallback` si ninguna |
| `empty` | No renderiza nada |
| `bundle/selected_item` | Renderiza el stack seleccionado del bundle |
| `special` | Modelos builtin: `banner`, `bed` (eliminado en 26.2), `bell`, `book`, `chest`, `conduit`, `copper_golem_statue`, `decorated_pot`, `end_cube`, `head`, `player_head`, `shield`, `shulker_box`, `trident`, (`standing_sign`/`hanging_sign` eliminados en 26.2) |

Propiedades útiles para packs personalizados:

- `condition`: `minecraft:custom_model_data` (lee `flags[i]`, `index` opcional),
  `minecraft:damaged`, `minecraft:broken`, `minecraft:selected`,
  `minecraft:using_item`, `minecraft:has_component`, `minecraft:component`, etc.
- `select`: **`minecraft:custom_model_data`** (lee `strings[i]`),
  `minecraft:display_context` (`gui`, `ground`, `head`, `fixed`, `firstperson_righthand`,
  `thirdperson_righthand`, `on_shelf` (1.21.9+)…), `minecraft:main_hand`,
  `minecraft:trim_material`, `minecraft:charge_type`, `minecraft:local_time`…
- `range_dispatch`: **`minecraft:custom_model_data`** (lee `floats[i]`),
  `minecraft:damage` (desgaste normalizado 0–1 por defecto), `minecraft:count`,
  `minecraft:cooldown`, `minecraft:crossbow/pull`, `minecraft:use_duration`,
  `minecraft:compass`, `minecraft:time`, `minecraft:bundle/fullness`…
- Tintes (`tints[]` de `model`, se aplican por `tintindex` del modelo):
  `constant`, `dye`, `firework`, `grass`, `potion`, `team`,
  `custom_model_data` (lee `colors[i]`).

### 3.3. Ejemplo 1 — ítem personalizado simple (textura propia)

`assets/mipack/items/moneda.json` (definición):

```json
{
  "model": {
    "type": "minecraft:model",
    "model": "mipack:item/moneda"
  }
}
```

`assets/mipack/models/item/moneda.json` (modelo plano):

```json
{
  "parent": "minecraft:item/generated",
  "textures": {
    "layer0": "mipack:item/moneda"
  }
}
```

Textura en `assets/mipack/textures/item/moneda.png`. Para verlo:

```
/give @s minecraft:paper[minecraft:item_model="mipack:moneda"]
```

(O sobreescribir un ítem vainilla creando `assets/minecraft/items/<id>.json`.)

### 3.4. Ejemplo 2 — variantes con `custom_model_data` (sistema 1.21.4+)

`assets/mipack/items/ficha.json`:

```json
{
  "model": {
    "type": "minecraft:select",
    "property": "minecraft:custom_model_data",
    "cases": [
      { "when": "oro",   "model": { "type": "minecraft:model", "model": "mipack:item/ficha_oro" } },
      { "when": "plata", "model": { "type": "minecraft:model", "model": "mipack:item/ficha_plata" } }
    ],
    "fallback": { "type": "minecraft:model", "model": "mipack:item/ficha" }
  }
}
```

```
/give @s minecraft:paper[minecraft:item_model="mipack:ficha",minecraft:custom_model_data={strings:["oro"]}]
```

Formato del componente (página `Data_component_format/custom_model_data`):

- `floats`: lista de floats → `range_dispatch` (si falta valor, usa `fallback`).
- `flags`: lista de booleanos → `condition`.
- `strings`: lista de strings → `select` (si falta valor, usa `fallback`).
- `colors`: lista de RGB (entero `R<<16+G<<8+B`, o `[r,g,b]` floats 0–1)
  → tintes `tints` del tipo `model`.
- Cada lector acepta `index` (default 0): un mismo ítem puede llevar varios
  valores independientes. Ejemplo completo:
  `/give @s bone[custom_model_data={floats:[4.0],strings:["foo:bar"],colors:[8323327]}]`

Ejemplo numérico (desgaste de herramienta personalizada):

```json
{
  "model": {
    "type": "minecraft:range_dispatch",
    "property": "minecraft:damage",
    "entries": [
      { "threshold": 0.0, "model": { "type": "minecraft:model", "model": "mipack:item/martillo_nuevo" } },
      { "threshold": 0.5, "model": { "type": "minecraft:model", "model": "mipack:item/martillo_gastado" } }
    ],
    "fallback": { "type": "minecraft:model", "model": "mipack:item/martillo_roto" }
  }
}
```

### 3.5. Sistema antiguo (≤ 1.21.3, NO usar en packs nuevos)

Antes se ponía `overrides` en `assets/minecraft/models/item/<id>.json`:

```json
{
  "parent": "minecraft:item/generated",
  "textures": { "layer0": "minecraft:item/paper" },
  "overrides": [
    { "predicate": { "custom_model_data": 1 }, "model": "mipack:item/moneda" }
  ]
}
```

con `/give @s minecraft:paper[minecraft:custom_model_data=1]`.
**Eliminado en 1.21.4.** Solo sirve para referencia/migración de packs viejos.

### 3.6. Formato de modelo crudo (`assets/<ns>/models/**/*.json`)

Fuente: `Model`. Campos principales:

- `parent`: otro modelo (`minecraft:item/generated` = plano desde `layer0`;
  `minecraft:item/handheld`, `minecraft:block/cube_all`…).
  Si hay `parent` + `elements`, `elements` gana.
- `textures`: variables (`layer0`, `particle`, o custom `#nombre`).
  Formato alternativo por variable: `{"sprite": "...", "force_translucent": false}`.
- `display`: transforms por contexto (`gui`, `head`, `ground`, `fixed`,
  `firstperson_righthand`, `thirdperson_righthand`…, `on_shelf` desde 1.21.9)
  con `rotation`, `translation` (±80), `scale` (máx 4).
- `gui_light`: `"front"` (plano) o `"side"` (como bloque).
- `elements`: cuboides (`from`/`to` entre −16 y 32), `rotation`
  (multi-eje permitido desde 1.21.11; antes un solo eje, ±45°),
  `faces` con `uv`, `texture` (`#var`), `cullface`, `rotation`, `tintindex`
  (−1 = sin tinte; otro valor = lo tiñe la fuente `tints[]` de la definición).
- `ambientocclusion`, `light_emission` (0–15), `shade_direction_override`.
- **Regla de atlas (1.21.11+)**: todas las texturas de un modelo de ítem deben
  venir del **mismo** atlas (`items` o `blocks`); las de bloque, del atlas `blocks`.

`blockstates/` (resumen; ver `Blockstates_definition` en la wiki):

```json
{
  "variants": {
    "": { "model": "mipack:block/mi_bloque" }
  }
}
```

---
