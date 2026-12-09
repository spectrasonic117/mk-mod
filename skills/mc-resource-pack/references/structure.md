# Estructura de carpetas, namespaces e idioma

> Árbol de carpetas de un resource pack, namespaces, reglas de nombres y archivos lang.
> Verificado contra minecraft.wiki (nov 2026). Java Edition.

Fuentes (minecraft.wiki): `Pack_format`, `Pack.mcmeta`, `Resource_pack`, `Tutorial:Creating_a_resource_pack`, `Model`, `Items_model_definition`, `Font`, `Font_definition`, `Sounds.json`, `Data_component_format`.

## 2. Estructura de carpetas y namespaces

Fuente: `Resource_pack` § "Directory structure".

```
<nombre-del-pack>/  o  <nombre-del-pack>.zip
├── pack.mcmeta          ← obligatorio (en la RAÍZ del zip, no dentro de subcarpeta)
├── pack.png             ← opcional (icono en el menú; PNG)
└── assets/
    └── <namespace>/     ← uno o varios; "minecraft" = vainilla (override), propio = añadidos
        ├── atlases/         ← *.json: qué imágenes entran en cada atlas (desde 1.19.3)
        ├── blockstates/     ← *.json: qué modelo usa cada estado de bloque
        ├── equipment/       ← *.json: apariencia de equipo puesto (desde 1.21.2)
        ├── font/            ← *.json: proveedores de fuentes (default.json, etc.)
        ├── items/           ← *.json: definiciones de modelo de ÍTEM (desde 1.21.4)
        ├── lang/            ← <codigo>.json: traducciones (en_us.json, es_es.json…)
        ├── models/
        │   ├── block/       ← modelos de bloques (solo organizativo desde 1.21.4)
        │   └── item/        ← modelos de ítems (solo organizativo desde 1.21.4)
        ├── particles/       ← *.json: texturas de partículas
        ├── shaders/         ← core/, include/, post/
        ├── post_effect/     ← *.json
        ├── sounds/          ← *.ogg (rutas espejo del id, ej. sounds/damage/hit4.ogg)
        ├── texts/           ← end.txt, credits.json, postcredits.txt, splashes.txt
        ├── textures/
        │   ├── block/       ← texturas de bloques (+ .png.mcmeta de animación)
        │   ├── item/        ← texturas de ítems
        │   ├── entity/      ← texturas de entidades (subcarpetas por entidad)
        │   ├── font/        ← PNG usados por proveedores bitmap
        │   ├── gui/sprites/ ← sprites de GUI (animables)
        │   ├── colormap/    ← foliage.png, grass.png, dry_foliage.png (256×256)
        │   ├── particle/, painting/, mob_effect/, map/, misc/, trims/, environment/, effect/
        │   └── … (ver árbol completo en la wiki)
        ├── waypoint_style/  ← *.json (barra de localización)
        ├── sounds.json      ← ¡en la RAÍZ del namespace! (assets/minecraft/sounds.json)
        ├── regional_compliancies.json
        └── gpu_warnlist.json
```

Conceptos clave:

- **Namespace**: `assets/<namespace>/...`. Para **reemplazar** algo vainilla se usa
  el namespace `minecraft` con la **misma ruta** que el archivo original
  (ej. `assets/minecraft/textures/block/stone.png`).
  Para **añadir** contenido propio se usa un namespace propio
  (ej. `assets/mipack/...`). En IDs se escribe `namespace:ruta`
  (ej. `mipack:item/moneda`).
- **Minúsculas obligatorio**: desde 1.11 todos los nombres de archivo del pack
  deben ir en minúsculas.
- Prioridad: en la lista de packs, el pack de **más arriba** gana; los archivos
  se fusionan (lang, sonidos sin `replace`, proveedores de fuente se añaden).
- Recursos vainilla para copiar rutas: extraer el `.jar` de la versión
  (carpeta `versions/` de `.minecraft`, abrir el jar como zip) o buscar en
  `.minecraft/assets/indexes/<version>.json` (índice de objetos hasheados).

---

## 7. Archivos de idioma (`lang/*.json`)

Fuente: `Resource_pack` § Language + tutorial § Adding languages.

- Ruta: `assets/<namespace>/lang/<codigo>.json` (ej. `en_us.json`, `es_es.json`).
- JSON plano clave→texto. Las claves vainilla: `block.minecraft.stone`,
  `item.minecraft.diamond_sword`, `subtitles.entity.player.hurt`…
- Ejemplo:

```json
{
  "item.mipack.moneda": "Moneda antigua",
  "subtitles.musica.mipack.tema": "Suena una melodía lejana",
  "menu.mipack.titulo": "Tienda (%1$s monedas)"
}
```

- Placeholders: `%s` (secuencial) o `%1$s`, `%2$s`… (índices desde 1,
  reordenables para gramática). Un `%` literal se escapa como `%%`.
- Los idiomas se **fusionan** entre packs: basta definir tus claves
  (el resto cae al pack de menor prioridad / vainilla).
- **Idioma nuevo completo**: registrar en `pack.mcmeta` + su `.json`:

```json
{
  "pack": { "description": "…", "min_format": 84, "max_format": 84 },
  "language": {
    "eo_uy": { "name": "Esperanto", "region": "Uruguay", "bidirectional": false }
  }
}
```

con `assets/minecraft/lang/eo_uy.json`. (`bidirectional: true` = derecha a
izquierda.)

---
