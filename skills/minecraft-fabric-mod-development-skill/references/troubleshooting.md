---
name: troubleshooting
---

# Troubleshooting y árbol de decisiones

## Errores comunes

| Error | Causa probable | Solución |
| --- | --- | --- |
| "Decompiled source not found" | Versión no descompilada | Ejecuta `decompile_minecraft_version` |
| "Mixin validation failed" | Clase/método no existe o firma incorrecta | Comprueba con `get_minecraft_source`; verifica mapping (`mojmap` en 26.1+) |
| "Documentation not found" | Docs desactualizados | `sync_fabric_docs` / `baritone_refresh_docs` |
| "Invalid mapping type" | Mapping erróneo para la versión | Fabric 26.1+ → `mojmap`; 1.x → `yarn` |
| "Path not found" | Ruta incorrecta / archivo inexistente | Verifica; WSL y Windows se normalizan |

## Validación: nunca declares "completo" sin validar

- Mixins → `analyze_mixin (source, mcVersion, mapping)`
- Access wideners → `validate_access_widener (content, mcVersion, mapping)`
- Compatibilidad → `compare_versions (fromVersion, toVersion, mapping)`
- Registros → `get_registry_data (version, registry)`

## Árbol de decisiones (tool selection)

```
El usuario quiere...

├─ Entender código de vanilla
│  ├─ Encontrar una clase → search_minecraft_code (searchType: "class")
│  ├─ Ver implementación → get_minecraft_source
│  └─ Encontrar todos los usos → search_indexed (tras indexar)
│
├─ Aprender conceptos de Fabric
│  ├─ Navegar temas → list_fabric_sections
│  ├─ Buscar funcionalidad → search_fabric_docs
│  └─ Leer guía completa → get_fabric_doc
│
├─ Escribir un mixin
│  ├─ Obtener clase objetivo → get_minecraft_source
│  ├─ Leer docs de mixins → get_fabric_doc (path: "develop/mixins.md")
│  └─ Validar mixin → analyze_mixin
│
├─ Acceder miembros privados
│  ├─ Ver qué existe → get_minecraft_source
│  ├─ Escribir access widener → [user escribe]
│  └─ Validar → validate_access_widener
│
├─ Portear un mod
│  ├─ Analizar origen → analyze_mod_jar
│  ├─ Revisar patrones Forge→Fabric → search_fabric_docs
│  ├─ Comparar versiones MC → compare_versions_detailed
│  └─ Validar código convertido → analyze_mixin
│
├─ Actualizar a nueva versión
│  ├─ Cambios de alto nivel → compare_versions
│  ├─ Diff de API → compare_versions_detailed
│  ├─ Cambios de registro → get_registry_data (ambas versiones)
│  └─ Guía de migración → search_fabric_docs (query: "migration")
│
└─ Entender mappings
   ├─ Traducir obfuscado → find_mapping
   ├─ Ver todos los mappings → list (en herramientas)
   └─ Convertir entre sistemas → find_mapping
```

## Elección de versión y mapping

```
¿Versión objetivo?
  └─ 26.1+ (actual, 2026) → mojmap
  └─ 1.x legacy → yarn
```

## Rendimiento

**Indexar una versión** (un solo uso, habilita búsqueda rápida):
```
index_minecraft_version (version, mapping)
search_indexed (query, version, mapping, types: ["method","field"], limit: 100)
```

**Busca directa** (lento, sin índice):
```
search_minecraft_code (version, query, searchType: "all", mapping, limit: 50)
```

**Cached** (rápido tras primera ejecución): `decompile_minecraft_version`,
`get_minecraft_source`, `get_registry_data`, docs (tras sync).

**No cacheado** (siempre fresco): `search_minecraft_code` (no indexado),
`analyze_mixin`, `validate_access_widener`, `compare_versions`.

## Formateo de salida al responder

**Al dar un mixin:**
1. Clase completa con imports.
2. Comando de validación que debe ejecutar el usuario.
3. Explicación de qué hace.
4. Advertencia de probar en dev antes de usar en producción.

**Al sugerir un access widener:**
1. Archivo completo (`accessWidener v2 named`).
2. Comando `validate_access_widener` con el contenido.

**Al mostrar diferencias de versión:**
1. Resumen de cambios.
2. Breaking changes destacados.
3. Acciones recomendadas.
4. Ejemplos de código de migración.

## Recordatorios críticos

- ✅ Usa `mojmap` (o `yarn` solo en 1.x legacy) — **nunca** mezcles mappings.
- ✅ Valida todo antes de declarar "completo".
- ✅ Sincroniza docs al inicio.
- ✅ Verifica compatibilidad de versiones (especialmente en porting).
- ✅ Usa el alcance de búsqueda apropiado (indexado vs directo).
- ✅ Proporciona los comandos de validación al usuario.
- ✅ Normaliza rutas (WSL y Windows soportados).
- ⛔ No asumas que una clase/método existe sin comprobar.
- ⛔ No proporciones pasos de validación parciales.
- ⛔ No ignores las diferencias de versión.
