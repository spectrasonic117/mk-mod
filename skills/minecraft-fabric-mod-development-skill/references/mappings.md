---
name: mappings
---

# Mappings: la era de versiones 26.x y el fin de Yarn en Fabric

## Cambios de versionado de Minecraft

Minecraft Java Edition abandonó la numeración de serie `1.x` y adoptó un **versionado
basado en el año calendario** (anunciado diciembre 2025):

- `26.x` = año 2026 (la versión estable lanzada fue **26.1**, marzo de 2026).
- **Ya no existen `1.22`, `1.23`, etc.** — cualquier referencia a `1.22` es obsoleta y no
  debe usarse.
- La evolución futura seguirá `27.x` (2027), `28.x` (2028)...

Comandos para ver lo disponible:

```
list_minecraft_versions      # releases + snapshots experimentales
list_fabric_versions         # versiones de Fabric loader disponibles por MC
```

## El cambio de mappings en Fabric 26.1 (MUY IMPORTANTE)

- **Antes de 26.1:** Yarn era el estándar *de facto* para Fabric (nombres legibles,
  comunidad).
- **A partir de 26.1:** Fabric **deja de soportar oficialmente Yarn**. Los mods deben
  migrar a los **mappings oficiales de Mojang** (`mojmap`).
- Los releases oficiales de Mojang en la era 26.x son **deobfuscados**: las JARs oficiales
  vienen con nombres legibles de clases/métodos/fields (ya no `a, b, c`).
- Yarn sigue siendo útil para revisar código en versiones antiguas (serie 1.x) y como
  referencia histórica, pero **no se debe elegir para proyectos nuevos en 26.1+**.

### ¿Por qué?

Mojang publica ahora sus propios mappings de modding (deobfuscados, basados en los nombres
originales del desarrollo). Yarn/Quilt Mapping han dejado de mantener versiones nuevas,
así que el ecosistema converge hacia los mappings oficiales.

## Tipos de mapping (en orden de preferencia para 26.1+)

| Mapping | Estado en 26.1+ | Uso recomendado |
| --- | --- | --- |
| **mojmap** (Mojang official) | ✅ Deobfuscado, con nombres legibles | **Desarrollo principal en 26.1+** |
| **intermediary** | ✅ Disponible | Puente de estabilidad entre versiones; soporte de cargadores |
| **yarn** | ⚠️ Solo versiones antiguas (1.x) | Ref. histórica; no para proyectos nuevos en 26.x |
| **official** (obfuscado) | ❌ Obsoleto (era 1.x) | Solo para versiones legacy con deobfuscación manual |

> **Nota:** Yarn/intermediary siguen siendo necesarios para mods de versiones antiguas
> (1.13.x – 1.21.11), pero los proyectos nuevos deben apuntar a 26.1+ con `mojmap`.

## Flujo de mapeo

```
# Buscar mapping entre sistemas
find_mapping (symbol: "LivingEntity", version: "26.1",
              sourceMapping: "mojmap", targetMapping: "intermediary")

# Traducir obfuscado → legible (legacy)
find_mapping (symbol: "a", version: "1.21.11",
              sourceMapping: "official", targetMapping: "mojmap")

# Traducir intermediary → yarn (versiones antiguas)
find_mapping (symbol: "class_1234", version: "1.21.11",
              sourceMapping: "intermediary", targetMapping: "yarn")
```

- `find_mapping` devuelve: clases, métodos (con descriptores) y fields.
- Funciona a través del límite entre versiones obfuscadas y deobfuscadas.

## Descomprimir / deobfuscación

```
# Versiones nuevas (26.1+): los mappings oficiales ya son legibles
decompile_minecraft_version (version: "26.1", mapping: "mojmap")

# Versiones antiguas: Yarn/Mojmap son esenciales
decompile_minecraft_version (version: "1.21.11", mapping: "yarn")

# Intermediary como puente
decompile_minecraft_version (version: "26.1", mapping: "intermediary")
```

El MCP server detecta automáticamente si una versión es obfuscada o deobfuscada y aplica
la cadena correcta; **no es necesario especificar el estado de desobfuscación**.

## Comparar versiones entre eras

```
compare_versions (
  fromVersion: "1.21.11",   # era obfuscada
  toVersion: "26.1",        # era deobfuscada
  mapping: "intermediary"   # puente estable entre eras
)
```

Para migraciones modernas dentro de 26.x:

```
compare_versions (
  fromVersion: "26.0",
  toVersion: "26.1",
  mapping: "mojmap"
)
```

## URIs de recursos

- `minecraft://mappings/{version}/{mapping}` — descarga de mappings.
- `minecraft://versions/list` — listado de versiones disponibles.

## Checklist para elegir mapping

- [ ] ¿El proyecto apunta a 26.1+? → `mojmap`
- [ ] ¿Es una versión antigua (1.x)? → `yarn` (o `mojmap` para referencia vanilla)
- [ ] ¿Necesito estabilidad entre versiones? → `intermediary` como puente
- [ ] ¿Comparo eras distintas (1.x → 26.x)? → `intermediary`
- [ ] Nunca mezclar mappings en el mismo contexto
