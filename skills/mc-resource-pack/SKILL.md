---
name: mc-resource-pack
description: Create, modify, diagnose and learn Minecraft Java Edition resource packs (paquetes de recursos / resourcepacks / RP) for versions 1.21.x and 26.x. Use this skill whenever the user mentions resource packs, resourcepack, pack.mcmeta, pack_format, custom textures, item models, custom_model_data, sounds.json, custom sounds/music, fonts, glyphs, imágenes en el chat con caracteres especiales, HUD/UI/entity textures, or says a pack won't load, appears incompatible, shows missing textures/models, or has silent sounds — even if they don't explicitly say "resource pack". También actívala para "hazme un rp", "reemplazar las texturas de X", "poner una imagen en el chat/libro/placa", "mis sonidos no suenan" o "mi pack no carga". Contiene referencias verificadas de la wiki (nov 2026), scripts de creación/validación y plantillas JSON.
---

# MC Resource Pack

Skill para trabajar con resource packs de **Minecraft Java Edition** (no Bedrock — Bedrock usa `manifest.json` y otro sistema). Soporta **1.21.x** y el nuevo esquema **26.x** (26.1–26.3), con énfasis en las versiones recientes.

**Idioma**: responde en el idioma del usuario (español o inglés). Rutas, claves JSON, comandos y nombres de archivo van siempre en inglés, tal cual los espera el juego.

## Archivos de esta skill

| Ruta | Qué contiene |
|---|---|
| `references/versions.md` | `pack.mcmeta`, tabla de formatos por versión, cambios 1.21.x → 26.x |
| `references/structure.md` | Árbol de carpetas, namespaces, reglas de nombres, archivos `lang` |
| `references/items-models.md` | Definiciones de ítem (1.21.4+), `custom_model_data`, modelos, blockstates |
| `references/textures.md` | PNG, tamaños, animaciones `.png.mcmeta`, colormaps, transparencia |
| `references/sounds.md` | `sounds.json`, `.ogg`, mono/estéreo, subtítulos, eventos propios |
| `references/fonts.md` | Glifos e imágenes en texto (proveedores `bitmap`/`space`/`reference`) |
| `references/testing.md` | Instalar, probar (F3+T), troubleshooting, distribuir |
| `scripts/new_pack.py` | Crea la estructura base + `pack.mcmeta` correcto para la versión |
| `scripts/validate_pack.py` | Valida/diagnostica un pack completo (carpeta o .zip) |
| `scripts/pack_formats.py` | Tabla de formatos que usan los otros scripts |
| `templates/` | JSON listos para copiar (ver `templates/README.md`) |

## Flujo de trabajo

1. **Identificar la tarea**: ¿crear desde cero, modificar uno existente, diagnosticar uno roto, o solo consultar? Actúa según las secciones de abajo.
2. **Determinar la versión objetivo**. Es crucial: define el formato de `pack.mcmeta` y, sobre todo, si se usa el sistema de ítems nuevo (1.21.4+) o el antiguo `overrides` (≤1.21.3). Si el usuario no la dice: pregúntala, o mírala en el `pack.mcmeta` del pack que va a modificar. En juego se ve con `/version` o **F3+V**.
3. **Leer solo las referencias necesarias** (tabla de arriba). No cargues todas: si el tema es sonidos, lee `sounds.md` y nada más.
4. **Validar al final**: `python3 scripts/validate_pack.py <pack> --game-version <versión>`. No des por terminado un trabajo con errores del validador.

## Crear un pack desde cero

```bash
python3 scripts/new_pack.py mi-pack --game-version 1.21.4   # o sin --game-version para 26.3
```

Esto crea `pack.mcmeta` con el formato correcto (clásico `pack_format` o moderno `min_format`/`max_format` según la versión), el árbol de carpetas y un `pack.png` placeholder.

Luego, según el contenido pedido, combina referencias + plantillas:

| Quiero... | Referencia | Plantilla |
|---|---|---|
| Un ítem personalizado con textura propia | `items-models.md` (Ejemplo 1) | `item-definition.json` + `item-model.json` |
| Variants de un ítem (varias texturas) | `items-models.md` (Ejemplo 2) | `item-variants-select.json` |
| Reemplazar una textura vainilla | `structure.md` (namespace `minecraft`) | — |
| Un bloque nuevo | `items-models.md` + `textures.md` | `blockstate-simple.json` + `model-cube-all.json` |
| Sonidos o música propios | `sounds.md` | `sounds.json` |
| Una imagen/icono en el chat o en un libro | `fonts.md` | `font-bitmap.json` |
| Nombres/traducciones de items | `structure.md` (sección de idioma) | `lang-es_es.json` |

Empieza siempre por la textura PNG (`assets/<ns>/textures/...`): sin ella el modelo se verá morado. Después el modelo, después la definición/registro.

Empaqueta para instalar (¡`pack.mcmeta` debe quedar en la raíz del zip!):

```bash
cd mi-pack && zip -r ../mi-pack.zip .
# macOS: copiar a ~/Library/Application Support/minecraft/resourcepacks/
```

## Modificar un pack existente

1. **Diagnostica primero** (`validate_pack.py <pack>`) y guarda el resultado: te dice si el pack ya venía roto, para no culparte de errores preexistentes ni "arreglarlos" sin querer.
2. **Lee su `pack.mcmeta`** para conocer la versión/formato, y comprueba qué sistema de ítems usa: si es ≤1.21.3 usa `overrides` + `custom_model_data` entero; **respeta el sistema existente** aunque esté obsoleto — cambiarlo a la vez que otro trabajo es romper compatibilidad con su versión.
3. **Explora la estructura** (`assets/<ns>/...`) y busca archivos parecidos al que vas a tocar: copia su estilo y convención.
4. **Haz cambios mínimos**; no reescribas archivos que no tengan que ver.
5. **Re-valida** y compara con el baseline del paso 1.

## Diagnosticar un pack roto

Ejecuta `validate_pack.py <pack>` (acepta carpeta o `.zip`) y usa esta tabla:

| Síntoma | Causa probable | Solución |
|---|---|---|
| El pack **no aparece** en la lista | `pack.mcmeta` con JSON inválido, o zip con el pack dentro de una subcarpeta | El validador lo detecta; recomprime el *contenido* de la carpeta |
| Aparece pero marcado **incompatible** | `pack_format`/`min_format` no coincide con tu versión | `versions.md` → tabla de formatos |
| Texturas **magenta/negro** (missing texture) | Ruta o mayúsculas mal, o falta el PNG | Validador + `structure.md` |
| Ítem muestra el **modelo de error** | Falta `fallback` en `select`/`range_dispatch`, modelo inexistente, o sistema `overrides` de ≤1.21.3 en una versión nueva | `items-models.md` |
| **Sonidos no suenan** | Una sola entrada mala invalida **todo** `sounds.json`; `.ogg` ausente; evento nuevo sin declarar | Validador + `sounds.md` |
| **Imagen en texto no aparece** | Falta el proveedor `bitmap`, el char sin asignar, o falta la clave `"font"` en el componente | `fonts.md` |
| **Lang** no se aplica | Idioma del juego distinto, o clave mal escrita (los lang fusionan, no reemplazan) | `structure.md` |
| No veo **mis cambios** | Recarga **F3+T**; el pack de arriba de la lista gana; reinicia si era cambio estructural | `testing.md` |

Mira siempre `logs/latest.log` — el juego indica exactamente qué archivo falló. Detalles en `testing.md`.

## Reglas que fallan una y otra vez

- **JSON estricto**: sin comas finales, sin comillas simples, UTF-8. El validador detecta claves duplicadas.
- **Todo en minúsculas** (rutas y archivos, desde 1.11). Excepción: archivos lang que coincidan con vanilla (`lol_US.json`).
- **`sounds.json` es frágil**: una entrada inválida hace que se ignore el archivo completo y vuelvan los sonidos vainilla. Valídadlo siempre.
- **`select`/`range_dispatch` sin `fallback`** → el juego muestra el modelo de error. Incluye siempre `fallback`.
- **1.21.4+ cambió todo lo de ítems**: `overrides` ya no existe; se usa `assets/<ns>/items/*.json` + componente `item_model`. En ≤1.21.3 es al revés. Comprueba la versión antes de escribir nada.
- Formatos de archivo: texturas **solo `.png`**, audio **solo `.ogg` (Vorbis)**, y en un `.zip` el `pack.mcmeta` va en la **raíz**.
- Nombres de archivo en minúsculas también dentro de `sounds.json` (`name`).

## Si falta contexto: investiga en la wiki

Las notas de `references/` están verificadas contra minecraft.wiki en **noviembre de 2026**. Si el usuario usa una versión más reciente, pide algo que no aparece aquí, o un dato es crítico (números de formato, esquemas JSON), **busca antes de inventar**:

- Fuente preferida: `https://minecraft.wiki/w/<Página>` — páginas clave:
  `Pack_format`, `Pack.mcmeta`, `Resource_pack`, `Items_model_definition`,
  `Model`, `Sounds.json`, `Font`, `Font_definition`,
  `Tutorial:Creating_a_resource_pack`, `Data_component_format`.
- Para buscar: `site:minecraft.wiki <tema>` o `minecraft.wiki <tema>`; para cambios recientes añade la versión (ej. `26.3 resource pack changes`).
- El validador avisa cuando un formato no está en la tabla local: en ese caso, verifica la tabla real en `Pack_format` y actualiza `scripts/pack_formats.py` con el dato nuevo (deja constancia de la fuente y fecha).
- Distingue siempre la tabla de formatos de **recursos** de la de **datos**: comparten números pero no son la misma tabla.

## Comandos útiles para probar en el juego

- Recargar packs: **F3+T**. Ver formato: **F3+V** o `/version`.
- Probar ítem: `/give @s minecraft:paper[minecraft:item_model="mipack:moneda"]`
  (variantes: `[minecraft:custom_model_data={strings:["oro"]}]`)
- Probar sonido: `/playsound mipack:musica.tema music @s`
- Probar imagen en texto:
  `/tellraw @a [{"text":"Moneda: "},{"text":"\uE000","font":"mipack:iconos"}]`

(Ejemplos exactos y más casos en `items-models.md`, `sounds.md`, `fonts.md` y `testing.md`.)
