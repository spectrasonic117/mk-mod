# Texturas

> PNG, tamaños, transparencia, animaciones .png.mcmeta, colormaps y límites de vainilla.
> Verificado contra minecraft.wiki (nov 2026). Java Edition.

Fuentes (minecraft.wiki): `Pack_format`, `Pack.mcmeta`, `Resource_pack`, `Tutorial:Creating_a_resource_pack`, `Model`, `Items_model_definition`, `Font`, `Font_definition`, `Sounds.json`, `Data_component_format`.

## 4. Texturas

Fuente: `Resource_pack` §§ Textures / Texture animation / Properties / Colormaps.

- Formato **PNG** (desde la 23w45a **solo** `.png`; nada de jpg).
- Nombres en **minúsculas**. Para retexturar, misma ruta en namespace `minecraft`.
- Tamaños: convención 16×16 (también 32×, 64×…; cada frame del mismo tamaño).
  Antes de 1.13 ancho y alto debían ser iguales (o alto múltiplo del ancho si
  animada); **desde 1.13** se aceptan no cuadradas (se verán estiradas en el
  modelo por defecto). Recomendación práctica: potencias de dos.
- Transparencia: la mayoría de bloques sólidos opacan todo; bloques "cutout"
  (cristal…) hacen transparentes los píxeles con alfa < 10 %; el resto de
  bloques e ítems renderizan semitransparencia tal cual. Los ítems sin bloque
  asociado y las entidades la soportan por defecto.
- Si falta una textura → **missing texture** (cuadros magenta/negro).
- `.png.mcmeta` junto a la textura:
  - Animación: `{"animation": {"frametime": 2, "interpolate": true, "frames": [...]}}`.
    Frames apilados verticalmente (u horizontales / tabla con `width`+`height`).
    Solo texturas dentro de un atlas. Mínimo válido: `{"animation": {}}`
    (1 frame por tick). Archivo ejemplo: `stone.png.mcmeta`.
  - Propiedades: `{"texture": {"blur": false, "clamp": true, "mipmap_strategy": "…",
    "alpha_cutoff_bias": 0.0}}`. `mipmap_strategy` (`auto`, `mean`, `cutout`,
    `strict_cutout`, `dark_cutout`) existe desde 1.21.11 (antes
    `darkened_cutout_mipmap` boolean, vida cortísima).
  - GUI nine-slice: `{"gui": {"scaling": {"type": "nine_slice", "width":…, "height":…,
    "border": {"left":…,"top":…,"right":…,"bottom":…}}}}`
    (`stretch` | `tile` | `nine_slice`).
  - Gorros de aldeano: `{"villager": {"hat": "full"|"partial"}}`.
- Colormaps: PNG de **256×256** en `textures/colormap/`
  (`grass.png`, `foliage.png`, `dry_foliage.png`). Se desactivan por bloque
  quitando `tintindex` del modelo.
- **Emisivo / OptiFine**: el juego vainilla **no** tiene texturas emisivas.
  Los packs `_e.png` emisivos son del ecosistema **OptiFine / Continuity /
  shaders**, no del formato vainilla. (En vainilla solo hay casos puntuales
  como texto brillante de carteles con tinta luminosa.)
- Sprites GUI animados, partículas, `map/decorations/*`, etc. también aceptan
  animación por estar en atlas.

---
