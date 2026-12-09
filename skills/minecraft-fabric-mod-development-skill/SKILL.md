---
name: minecraft-fabric-mod-development
description: >
  Guía completa para desarrollar mods de Minecraft con el cargador Fabric (y portar mods
  desde Forge/NeoForge). Cubre setup de entorno, mixins, access wideners, análisis y
  porting de mods, migración entre versiones y el uso de los MCP servers disponibles
  (minecraft-dev-mcp, fabric-docs-mcp, baritone-docs-mcp). Incluye las particularidades
  de la nueva era de versiones: Minecraft usa ahora un versionado basado en el año
  (26.x para 2026; la versión estable es 26.1 desde marzo de 2026) y, desde 26.1, Yarn
  dejó de ser oficialmente soportado por Fabric — se debe migrar a los mappings oficiales
  de Mojang. Activa esta skill cuando necesites: crear un mod Fabric, escribir/validar
  un mixin, abrir miembros privados con access widener, analizar un jar existente,
  portear un mod Forge, actualizar un mod entre versiones de Minecraft, o entender el
  código fuente de vanilla y la documentación de Fabric.
---

# Minecraft Fabric Mod Development

Esta skill provee orientación completa para desarrollo de mods de Minecraft con Fabric,
incluyendo porting desde otros cargadores (Forge, NeoForge). Integra tres MCP servers
que proveen las herramientas disponibles en el entorno:

- **minecraft-dev-mcp** — Herramientas centrales para acceder, descompilar y analizar
  código fuente de Minecraft.
- **fabric-docs-mcp** — Documentación oficial de Fabric, con contenido específico por
  versión.
- **Baritone** — Documentación de la librería de pathfinding (útil para mods de IA).

## Cuándo activar esta skill

- Crear/modificar un mod Fabric desde cero o a partir de un ejemplo.
- Escribir un **mixin** e inyectarlo en una clase de vanilla.
- Acceder a miembros `private`/`protected` mediante un **access widener**.
- **Analizar** un jar de mod existente (metadatos, mixins, dependencias).
- **Portear** un mod de Forge/NeoForge a Fabric.
- **Actualizar** un mod para una nueva versión de Minecraft.
- Entender el código fuente de vanilla o buscar patrones en la codebase.

> ⚠️ **Regla de oro: NUNCA declares que una solución está completa sin validar** con
> `analyze_mixin`, `validate_access_widener`, `compare_versions` o `get_registry_data`.

## Versionado actual (IMPORTANTE)

Minecraft cambió de versionado a uno **basado en el año calendario**:

- La versión estable actual es **26.1** (marzo de 2026).
- La numeración de la edición 2026 es **26.x**; la numeración 1.x finalizó con la
  última versión de esa serie. **Ya no existe `1.22` / `1.23`**.
- Hay disponibles *snapshots* experimentales y releases oficiales (`list_minecraft_versions`).

> **Atención con los mappings:** desde Fabric 26.1, **Yarn dejó de ser oficialmente
> soportado por Fabric**. Los mods nuevos y las migraciones deben usar los **mappings
> oficiales de Mojang** (ahora deobfuscados, con nombres legibles). Yarn todavía sirve en
> versiones anteriores y como referencia, pero no es la elección recomendada para 26.1+.

## Inicio rápido

1. Sincroniza la documentación (la documentación obsoleta es la causa #1 de errores):

```
sync_fabric_docs
baritone_refresh_docs
```

2. Confirma las versiones disponibles:

```
list_minecraft_versions        # ej. 26.1, 26.2, snapshots experimentales
list_fabric_versions           # ej. 0.16.x para 26.1
```

3. Descompila la versión objetivo si no está cacheada:

```
decompile_minecraft_version (version: "26.1", mapping: "mojmap")
```

## Flujos de trabajo esenciales

### 1. Entender código de vanilla

```
search_minecraft_code (version: "26.1", query: "LivingEntity", searchType: "class", mapping: "mojmap")
get_minecraft_source (version: "26.1", className: "net.minecraft.world.entity.LivingEntity", mapping: "mojmap")
```

- Consulta primero la documentación de Fabric (prioridad 1) para la forma correcta de
  registrarte, y el código fuente de vanilla (prioridad 2) para ver la implementación.

### 2. Escribir un mixin (flujo obligatorio)

```
# 1. Entender la clase objetivo
get_minecraft_source (version: "26.1", className: "net.minecraft.world.entity.Entity", mapping: "mojmap")
get_fabric_doc (path: "develop/mixins.md", mcVersion: "latest")

# 2. Escribe el mixin basado en la fuente y la docs ...

# 3. VALIDA SIEMPRE ANTES DE DECLARARLO COMPLETO
analyze_mixin (source: "[tu código]", mcVersion: "26.1", mapping: "mojmap")
```

Reglas críticas:
- Verifica que los *injection points* y las firmas de método existan en esa versión.
- La prioridad de mixin puede causar conflictos con otros mods.
- Re-valida después de cada corrección.

### 3. Access wideners

```
# 1. Comprueba la visibilidad de los miembros
get_minecraft_source (version: "26.1", className: "[clase]", mapping: "mojmap")

# 2. Escribe el archivo .accesswidener ...

# 3. VALIDA
validate_access_widener (content: "[contenido]", mcVersion: "26.1", mapping: "mojmap")
```

Sintaxis (`accessWidener v2 named`):

```
accessible class net/minecraft/class/Name
accessible method net/minecraft/class/Name methodName (Lparams;)Lreturn;
accessible field net/minecraft/class/Name fieldName Ltype;
extendable class net/minecraft/class/Name
mutable field net/minecraft/class/Name fieldName Ltype;
```

### 4. Analizar un mod existente

```
analyze_mod_jar (jarPath: "[ruta]", includeAllClasses: true, includeRawMetadata: true)
remap_mod_jar (inputJar, outputJar, mcVersion, toMapping: "mojmap")
```

- Rutas WSL (`/mnt/c/...`) y Windows (`C:\...`) se normalizan automáticamente.

### 5. Migración / porting entre versiones de Minecraft

```
# Vista general de cambios
compare_versions (fromVersion: "26.0", toVersion: "26.1", mapping: "mojmap")
# Diferencias detalladas de API
compare_versions_detailed (fromVersion, toVersion, mapping: "mojmap",
                           packages: ["net.minecraft.world"], maxClasses: 500)
# Registros
get_registry_data (version: "26.0", registry: "blocks")
get_registry_data (version: "26.1", registry: "blocks")
search_fabric_docs (query: "migration", mcVersion: "all")
```

Checklist de breaking changes: re-nombres y movimientos de clases, cambios de firma de
método, cambios de tipo de campo, cambios de IDs de registro y APIs removidas/deprecadas.

### 6. Porting Forge → Fabric

- `fabric.mod.json` reemplaza `mods.toml`; los entrypoints se registran dentro del
  archivo y en las clases correspondientes (`ModInitializer`, `ClientModInitializer`).
- `@Mod` / `MinecraftForge.EVENT_BUS.register()` → callbacks y registración directa.
- `@SubscribeEvent` → registración directa del método en el evento.
- `Capabilities` → Cardinal Components API.
- `@ObjectHolder` → `Registry.register()` en `onInitialize`.
- CoreMods/ASM de Forge → mixins Fabric (validar con `analyze_mixin`).
- Consulta la tabla completa en `references/porting.md`.

## Mappings

Usa **los mappings oficiales de Mojang (`mojmap`)** en 26.1+ (deobfuscados, con nombres
legibles). Para versiones antiguas de la serie 1.x Yarn puede servir, pero **no mezcles
tipos de mapping en el mismo contexto** y no asumas que un método existe sin comprobarlo.
Consulta `references/mappings.md` para la guía profunda (deobfuscación, `intermediary`,
`find_mapping`).

## Estrategia de búsqueda

- **Documentación Fabric** (prioridad 1): `search_fabric_docs`, `get_fabric_doc`,
  `list_fabric_sections`, `get_fabric_doc_headings`.
- **Código fuente vanilla** (prioridad 2): `get_minecraft_source`, `search_minecraft_code`.
- **Búsqueda a gran escala**: primero `index_minecraft_version` (un solo uso por versión)
  y luego `search_indexed` (muy rápido).
- **Baritone** (solo mods de pathfinding): `baritone_search_docs`, `baritone_read_doc`.

## Manejo de errores

| Error | Causa probable | Solución |
| --- | --- | --- |
| "Decompiled source not found" | Versión no descompilada | `decompile_minecraft_version` |
| "Mixin validation failed" | Clase/método no existe o firma incorrecta | Comprueba en `get_minecraft_source`; asegúrate del mapping correcto |
| "Documentation not found" | Docs desactualizados | `sync_fabric_docs` / `baritone_refresh_docs` |
| "Invalid mapping type" | Fabric 26.1+ usa mappings de Mojang | `mojmap`; verifica con `list_minecraft_versions` |
| "Path not found" | Ruta incorrecta | Verifica que el archivo existe; WSL y Windows se normalizan |

## Ejemplo: mixin para prevenir daño por caída

```java
// mixin de ejemplo — VALIDA ANTES DE USAR EN PRODUCCIÓN
@Mixin(Entity.class)
public class FallDamagePreventionMixin {
    @Inject(method = "causeFallDamage", at = @At("HEAD"), cancellable = true)
    private void onFallDamage(LivingEntity entity, float amount, float damageMultiplier, DamageSource source, CallbackInfoReturnable<Boolean> cir) {
        cir.setReturnValue(false); // cancela el daño por caída
    }
}
```

Validación (¡crítico, ejecútalo!):

```
analyze_mixin (
  source: "[código anterior]",
  mcVersion: "26.1",
  mapping: "mojmap"
)
```

Prueba primero en un mundo de desarrollo y revisa posibles conflictos con otros mods.

## Recursos

- `references/mcp-tools.md` — Catálogo completo de herramientas, URIs de recursos, rendimiento.
- `references/porting.md` — Tablas Forge→Fabric y flujos de porting/migración.
- `references/mappings.md` — Mappings, deobfuscación y la era de versiones 26.x.
- `references/troubleshooting.md` — Árbol de decisiones detallado y soluciones.
