# Probar, diagnosticar y distribuir

> Instalación, F3+T, checklist de errores comunes, log y distribución del pack.
> Verificado contra minecraft.wiki (nov 2026). Java Edition.

Fuentes (minecraft.wiki): `Pack_format`, `Pack.mcmeta`, `Resource_pack`, `Tutorial:Creating_a_resource_pack`, `Model`, `Items_model_definition`, `Font`, `Font_definition`, `Sounds.json`, `Data_component_format`.

## 8. Probar y verificar el pack

Fuentes: tutorial §§ Testing/Troubleshooting/Server, `Resource_pack` § Behavior.

1. **Instalación**: carpeta o `.zip` en la carpeta `resourcepacks`
   (Opciones → Resource Packs → "Open Pack Folder"; `%appdata%/.minecraft/resourcepacks`
   en Windows, `~/Library/Application Support/minecraft/resourcepacks` en macOS,
   `~/.minecraft/resourcepacks` en Linux). En el `.zip`, `pack.mcmeta` va en la
   **raíz**.
2. Activar en Opciones → Resource Packs (arrastrar y soltar el zip/carpeta a la
   ventana también funciona). Orden: el de **arriba** tiene prioridad.
3. **Recarga rápida**: **F3+T** recarga todos los packs (sonidos, modelos,
   fuentes, lang) sin reiniciar. Para cambios estructurales a veces conviene
   quitar y re-aplicar el pack.
4. **Formato del pack**: si no aparece en la lista → `pack.mcmeta` mal formado
   (llaves/comas/comillas/corchetes, **sin trailing commas**). Si aparece como
   **incompatible** → `pack_format`/`min_format` no coincide con la versión.
   Nota del tutorial: algunos lanzadores/juegos viejos no reconocen
   `min_format`/`max_format` (usar `pack_format` si apuntas a ≤ 1.21.8).
5. **Errores de JSON**: mirar el log (`logs/latest.log`) — el juego registra
   qué archivo falló. Checklist:
   - JSON válido (validador tipo jsonformatter), sin comas finales.
   - Todo en **minúsculas** (rutas y `name` en `sounds.json`).
   - Rutas exactas (namespaces, `textures/` vs `texture/`, `sounds.json` en raíz
     del namespace).
   - Un error en `sounds.json` invalida **todo** el archivo (vuelve al vainilla).
   - Texturas solo `.png`; `.ogg` solo Vorbis para audio.
6. **Probar contenido**: `/playsound`, `/give` con componentes
   (`item_model`, `custom_model_data`), `/tellraw` con `"font"`,
   cambiar idioma del juego para `lang`, F3+V o `/version` para el formato.
7. **Distribuir**: `.zip` con `pack.mcmeta` en raíz.
   - Mundo singleplayer: `resources.zip` dentro de la carpeta del mundo
     (se auto-aplica al jugarlo).
   - Servidor: subir el zip a un host HTTPS con enlace directo y ponerlo en
     `server.properties` → `resource-pack=<URL>` (+ `require-resource-pack=true`
     para forzarlo). Icono del servidor: `server-icon.png` de 64×64 en la
     carpeta del servidor.
   - `pack.png` (cualquiera o 64×64+) como icono del pack en el menú.

---
