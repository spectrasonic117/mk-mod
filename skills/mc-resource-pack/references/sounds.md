# Sonidos (sounds.json)

> Esquema de sounds.json, rutas .ogg, mono/estéreo, subtítulos y eventos propios.
> Verificado contra minecraft.wiki (nov 2026). Java Edition.

Fuentes (minecraft.wiki): `Pack_format`, `Pack.mcmeta`, `Resource_pack`, `Tutorial:Creating_a_resource_pack`, `Model`, `Items_model_definition`, `Font`, `Font_definition`, `Sounds.json`, `Data_component_format`.

## 5. Sonidos (`sounds.json`)

Fuentes: `Sounds.json`, `Tutorial:Creating_a_resource_pack` §§ sonidos.

- Ubicación: **`assets/<namespace>/sounds.json`** (raíz del namespace, NO dentro
  de `sounds/`). Los `.ogg` van en `assets/<ns>/sounds/<ruta>.ogg`.
- **Las claves de evento NO llevan namespace**: el namespace lo da la carpeta.
  Un `assets/mipack/sounds.json` con clave `"musica.tema"` define el evento
  `mipack:musica.tema` en juego. Para tocar/vainilla eventos (`entity.player.hurt`…)
  el `sounds.json` debe ir en **`assets/minecraft/sounds.json`**, porque el evento
  vainilla es `minecraft:entity.player.hurt`.
- Para **reemplazar** un sonido vainilla basta poner el `.ogg` con la misma
  ruta en namespace `minecraft` (ej. `assets/minecraft/sounds/music/game/end/boss.ogg`).
  Para **añadir** sonidos a un evento (o crear eventos propios) hay que
  declarar el evento en `sounds.json`.
- Esquema (Java; el campo `category` se eliminó en 1.10 — la categoría la decide
  lo que reproduce el evento):

```json
{
  "entity.player.hurt": {
    "replace": false,
    "subtitle": "subtitles.entity.player.hurt",
    "sounds": [
      "damage/hit1",
      "damage/hit2",
      { "name": "mipack:damage/hit4", "volume": 1.0, "pitch": 1.0, "weight": 2, "stream": false }
    ]
  },
  "musica.tema": {
    "sounds": [
      { "name": "mipack:musica/tema", "stream": true }
    ]
  }
}
```

- Campos por sonido-objeto: `name` (ruta sin `.ogg`; `namespace:` opcional,
  default `minecraft`; sin espacios), `volume` (> 0, default 1),
  `pitch` (> 0, default 1), `weight` (default 1, entero ≥ 1),
  `stream: true` **recomendado para música/sonidos largos** (solo 4 instancias
  simultáneas si es `true`), `attenuation_distance` (default 16),
  `preload`, `type`: `"file"` (default) o `"event"` (reutilizar otro evento).
- `replace: true` sustituye la lista vainilla del evento; `false`/ausente la amplía.
- `subtitle`: clave de `lang` o texto; si se omite, sin subtítulos.
- **Mono vs estéreo**: mono (1 canal) = posicional (el volumen baja con la
  distancia); estéreo (2 canales) = global (música, ambiente). ¡Exportar en el
  formato correcto según el uso!
- **¡Frágil!**: si **una sola entrada** no cumple las reglas, **todo el
  `sounds.json` se ignora** y se usa el vainilla (nota al pie de la wiki).
  El tutorial añade: con error en `sounds.json`, ninguno de sus sonidos aparece.
- Eventos propios: se reproducen con `/playsound <id> <source> @s`
  (ej. `/playsound mipack:musica.tema music @s`) o con bloques musicales +
  cabezas. Ojo técnico: no se pueden registrar eventos en el registry del
  servidor (`minecraft:sound_event`); donde se exige evento de servidor solo
  valen los vainilla (existe forma objeto `{sound_id, range}` en algunos casos).
- Nueva categoría de sonido `ui` (1.21.6). Ejemplo de evento añadido tarde:
  `item.underwater_saddle.equip` (nautilus, 1.21.11).
- Testeo: F3+T recarga packs; `/playsound` para probar; si el evento tiene
  varias entradas, puede tocar repetir (selección aleatoria con `weight`).
- Herramientas: Audacity (editar), cualquier conversor a `.ogg`
  (Vorbis). Los nombres de archivo, en minúsculas.

---
