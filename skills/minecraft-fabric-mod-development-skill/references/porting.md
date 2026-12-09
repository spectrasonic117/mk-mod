---
name: porting
---

# Porting Forge/NeoForge → Fabric

## Tabla de traducción Forge → Fabric

| Patrón Forge / NeoForge | Equivalente en Fabric | Notas |
| --- | --- | --- |
| `@Mod` annotation + `MinecraftForge.EVENT_BUS.register()` | `fabric.mod.json` + callbacks por clase | Los callbacks se registran directamente en el initializer |
| `@SubscribeEvent` | Registración directa del método en el evento | Ver `events` de Fabric docs |
| `Capabilities` | **Cardinal Components API** | Librería separada; no viene incluida por defecto |
| `@ObjectHolder` | `Registry.register()` en `onInitialize` | Directo, sin ObjectHolder |
| `ForgeConfig` / config system | **Cloth Config API** o config manual | Librería externa |
| `@OnlyIn(Dist.CLIENT)` | Entry point `client` en `fabric.mod.json` | Entrypoints separados para client/server |
| `SimpleChannel` (networking) | **Fabric Networking API** | Protocolo diferente, verifica la docs |
| `@Mod.EventBusSubscriber` | `ClientModInitializer` / `DedicatedServerModInitializer` | Separación client/server |
| `CoreMods` / ASM inyectado | **Mixins Fabric** | Validar cada mixin con `analyze_mixin` |
| `mods.toml` | `fabric.mod.json` | Dependencias via `depends` / `recommends` |
| `FMLJavaModLoadingContext` | `ModInitializer` / entrypoints | `fabric.mod.json` especifica entrypoints |

## Flujos de porting

### Porting de un mod Forge completo

```
# 1. Analiza el mod original
analyze_mod_jar (jarPath: "[forge-mod.jar]",
                 includeAllClasses: true,
                 includeRawMetadata: true)

# 2. Revisa: @Mod, handlers de eventos, sistema de capacidades, proxies sided
# 3. Busca equivalentes en Fabric docs
search_fabric_docs (query: "[concepto Forge]", mcVersion: "latest")
get_fabric_doc (path: "develop/[tema].md", mcVersion: "latest")

# 4. Aplica las traducciones de la tabla

# 5. Verifica compatibilidad de versiones de Minecraft
get_minecraft_source (version: "[version objetivo]",
                      className: "[clase necesaria]", mapping: "mojmap")
compare_versions (fromVersion: "[version Forge]",
                  toVersion: "[version Fabric]", mapping: "mojmap")

# 6. Si el mod usa CoreMods/ASM → reconvierte a mixins
analyze_mixin (source: "[mixin convertido]",
               mcVersion: "[versión]", mapping: "mojmap")
```

### Migración a una nueva versión de Minecraft

```
# 1. Vista general
compare_versions (fromVersion, toVersion, mapping: "mojmap")

# 2. Diferencias de API por paquete
compare_versions_detailed (fromVersion, toVersion, mapping: "mojmap",
                           packages: ["net.minecraft.world"],
                           maxClasses: 500)

# 3. Registros
get_registry_data (version: "[antiguo]", registry: "blocks")
get_registry_data (version: "[nuevo]", registry: "blocks")

# 4. Guía de migración
search_fabric_docs (query: "migration", mcVersion: "all")
```

## Checklist de porting

- [ ] `fabric.mod.json` creado con dependencias correctas
- [ ] Entrypoints registrados (`ModInitializer`, `ClientModInitializer`...)
- [ ] Eventos migrados al sistema de Fabric
- [ ] Capabilities → Cardinal Components API (si se usaban)
- [ ] Objetos registrados con `Registry.register()`
- [ ] Mixins/ASM convertidos y validados con `analyze_mixin`
- [ ] Mappings usados consistentes (`mojmap` en 26.1+, `yarn` en 1.x legacy)
- [ ] Acceso a miembros privados cubierto con access widener + `validate_access_widener`
- [ ] Compatibilidad entre versiones verificada con `compare_versions`
- [ ] Instrucciones de prueba y advertencia de conflictos provistas

## Reglas críticas

- `fabric.mod.json` **reemplaza** `mods.toml` por completo.
- El archivo de configuración de mixins (`modid.mixins.json`) debe ir en el root del jar.
- El access widener (`modid.accesswidener`) debe listarse en `fabric.mod.json`.
- El sistema de eventos de Fabric es **arquitectónicamente distinto** al de Forge:
  verifica siempre la docs oficial antes de asumir equivalencia.
- Los mixins de Fabric **no son intercambiables** con CoreMods/ASM de Forge: se reescriben.

## Ejemplo: fabric.mod.json (26.1+)

```json
{
  "schemaVersion": 1,
  "id": "mimod",
  "version": "1.0.0",
  "name": "MiMod",
  "description": "Un mod Fabric portado desde Forge",
  "environment": "*",
  "entrypoints": {
    "main": ["com.ejemplo.MiModInitializer"],
    "client": ["com.ejemplo.MiModClientInitializer"]
  },
  "mixins": ["mimod.mixins.json"],
  "accessWidener": "mimod.accesswidener",
  "depends": {
    "fabricloader": ">=0.16.0",
    "minecraft": "~26.1",
    "java": ">=21",
    "fabric-api": "*"
  }
}
```

**Referencia:** `fabric://docs/develop/getting-started.md` y la guía `fabric://docs/develop/porting.md`.
