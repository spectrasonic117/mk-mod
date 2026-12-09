# Fuentes y glifos (imágenes en texto)

> Proveedores bitmap/reference/space para mostrar imágenes con caracteres especiales.
> Verificado contra minecraft.wiki (nov 2026). Java Edition.

Fuentes (minecraft.wiki): `Pack_format`, `Pack.mcmeta`, `Resource_pack`, `Tutorial:Creating_a_resource_pack`, `Model`, `Items_model_definition`, `Font`, `Font_definition`, `Sounds.json`, `Data_component_format`.

## 6. Fuentes y glifos personalizados (imágenes en texto)

Fuentes: `Font`, `Font_definition`
(estructura vainilla confirmada en la wiki japonesa `フォントのカスタマイズ`).

### 6.1. Dónde viven

- `assets/<namespace>/font/<nombre>.json` (ej. `assets/mipack/font/iconos.json`).
- La fuente por defecto es **`minecraft:default`**.
- Un archivo de fuente = `{ "providers": [ … ] }`. Los proveedores de packs de
  **menor prioridad se añaden al final**; ante el mismo carácter, **gana el
  primer proveedor** de la lista. (Por eso tu bitmap debe ir antes / en un
  archivo propio.)
- La vainilla arma `default.json` con proveedores **`reference`** a
  `include/space`, `include/default` (Mojangles) e `include/unifont`
  (archivos en `assets/minecraft/font/include/*.json`). O sea: el mecanismo
  oficial de "incluir" otra fuente es el proveedor `reference`
  (`{"type": "reference", "id": "minecraft:include/space"}`), que además
  garantiza carga única.
- Uso en juego: la clave **`font`** de los componentes de texto
  (default `minecraft:default`). Aplica al componente entero; para mezclar
  texto normal + icono se usan varios componentes:
  `/tellraw @a [{"text":"Moneda: "},{"text":"\uE000","font":"mipack:iconos"}]`
  Vale en chat, carteles, libros, nombres de ítems, títulos, etc.
- Legado: antes de 1.13 se reemplazaba `textures/font/ascii.png`
  (`font.txt`); desde 1.13 el sistema es JSON con proveedores
  (el proveedor `legacy_unicode` se eliminó en 1.20; `unihex` lo sustituye).

### 6.2. Proveedor `bitmap` (el que usarás para imágenes)

```json
{
  "providers": [
    {
      "type": "bitmap",
      "file": "mipack:font/iconos.png",
      "ascent": 7,
      "height": 8,
      "chars": ["\uE000\uE001\uE002\uE003"]
    }
  ]
}
```

- `file`: PNG en `assets/<ns>/textures/...` (normalmente `textures/font/`).
  Puede ser cualquier tamaño; glifos de **cualquier color** (los blancos se
  tiñen con el color del texto; los negros siempre negros). Glifo máx 256×256.
- `chars`: una string por **fila**; la imagen se corta en una cuadrícula
  (nº strings = filas; longitud de la más larga = columnas).
  Los anchos se autodetectan por la última columna con alfa > 0.
- `height`: escala (default 8; que coincida con el alto del glifo o se deforma).
  `ascent`: desplazamiento vertical (vainilla: 7 con height 8).
  Para imágenes grandes (ilustraciones de libro) se suben ambos
  (ej. `height` 130 / `ascent` 80; respeta `ascent < height`).
- Rellena huecos con `\u0000`. Codepoints > U+FFFF con **pares subrogados**:
  alta = `((C−65536) − (C % 1024)) / 1024 + 55296`,
  baja = `(C % 1024) + 56320`.
- Caracteres recomendados: **Private Use Area U+E000–U+EFFF** (no colisionan
  con texto real). La wiki confirma que Unifont cubre PUAs desde 1.21.6/1.21.11,
  pero tus bitmaps tienen prioridad igualmente.
- Colores: dibuja en blanco si quieres que el icono herede el color del texto
  (chat, prefijos…); dibuja en color si debe verse siempre igual.

### 6.3. Otros proveedores

- `space`: anchos de caracteres invisibles:
  `{"type": "space", "advances": {" ": 4, "\uE010": 10}}`
  (la default define espacio=4 y ZWNJ=0; negativos → 0 en chat).
- `reference`: `{"type": "reference", "id": "<ns>:<fuente>"}` (reutilizar otra
  fuente una sola vez).
- `ttf`: incrusta `.ttf`/`.otf` de `assets/<ns>/font/`
  (`file`, `size`, `oversample`, `shift: [x, y]`, `skip`).
- `unihex`: Unifont en `.hex` dentro de un zip (`hex_file`, `size_overrides`
  opcional desde 1.21.6).
- `filter` por proveedor: `{"uniform": true/false, "jp": true/false}`
  (opciones "Force Uniform"/variantes JP del menú).

---
