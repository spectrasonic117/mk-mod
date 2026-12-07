# mkmod Fabric scaffolder
Workspace now has an unborn Git branch with no baseline commit; do not bootstrap one implicitly. Test runner: `make test`, plus Gradle builds from generated projects.

## Specs

- S1: “la idea es que use el comando en terminal `mkmod`, me pregunte que nombre tendrá el proyecto y me deje seleccionar entre alguna version de minecraft y cree un proyecto de un mod para minecraft java segun la version que elijamos”
- S2: “en el caso de la version 1.21.11, se usan yarn mappings, pero a partir de version 26.1.2 26.2, 26.3, se usan los mappings de mojang oficiales, pero aun asi lee cada unos de los archivos, se cuidadoso con eso”
- S3: “el namespace de cada proyecto generado será bajo `com.spectrasonic.{projectname}`”
- S4: “se usa gradle por defecto, en este caso los mods que haremos tienen el cliente y server separado  o en split (para mi mejor ya que la gran mayoria de mods que hago, son server-side)”
- S5: “al final funciona de 2 maneras, con python o con bash, en el repositorio de mkplugin-bin tiene un `makefile` en este caso lee para entender y harmeos lo mismo para \"instalar el binario\" y se usado, se pueden copiar los archivos para que siempre los tenga a mano el binaro”

## Tasks

- T1 · S1–S4 · inline · done · CLI tests RED (missing executable), then GREEN across all four versions and rejected inputs; `bash -n mkmod` passed.
- T2 · S5 · inline · done · Risk: item 5 (local installer writes executable and templates) · install test RED (no target), then GREEN in a relocated checkout, independent verifier PASS and parent `DESTDIR`/`PATH` probe PASS.
- T3 · S1–S5 · inline · blocked on Maven Fabric TLS for 1.21.11 · generated 26.1.2, 26.2 and 26.3 built JARs. Generated 1.21.11 remains unverified: Gradle failed during HTTPS dependency resolution at Maven Fabric in both runs (job-3 and job-4). The original 1.21.11 template built successfully. Native assessment refused the untracked candidate without an explicit declaration; current Git branch is unborn. No native review or initial commit started.

## Log

### L1

Necesito crear un script de bash muy parecido al mkplugin `https://github.com/spectrasonic117/mkplugin-bin` la idea es que use el comando en terminal `mkmod`, me pregunte que nombre tendrá el proyecto y me deje seleccionar entre alguna version de minecraft y cree un proyecto de un mod para minecraft java segun la version que elijamos

en el caso de la version 1.21.11, se usan yarn mappings, pero a partir de version 26.1.2 26.2, 26.3, se usan los mappings de mojang oficiales, pero aun asi lee cada unos de los archivos, se cuidadoso con eso

el namespace de cada proyecto generado será bajo `com.spectrasonic.{projectname}` 

se usa gradle por defecto, en este caso los mods que haremos tienen el cliente y server separado  o en split (para mi mejor ya que la gran mayoria de mods que hago, son server-side)

si tienes dudas preguntame y podemos hacer pulir y mejorar, al final funciona de 2 maneras, con python o con bash, en el repositorio de mkplugin-bin tiene un `makefile` en este caso lee para entender y harmeos lo mismo para "instalar el binario" y se usado, se pueden copiar los archivos para que siempre los tenga a mano el binaro

### L2

The reference installs Bash by default and leaves Python optional/commented out. Implement the Bash entry point requested in L1 without a second runtime. Preserve distinct Loom and Java setup in each supplied template. Published Minecraft, Gradle, Fabric and Loom coordinates responded successfully. No Git repository was present; do not create one as a side effect.

### L3

Procede a implementar el script y lo necesario

### L4

`bash -n mkmod`, `make test` (3 tests), CLI help, and an isolated staged install followed by `mkmod` on PATH passed. Independent S5 verification passed. The original build of 26.1.2 reached Loom, then the remote TLS handshake failed on Maven Fabric despite the artifact being accessible via the independent HTTP probe. This predates the generated project changes. Job-3 built 26.1.2 and 26.3 successfully, but transitive dependencies for 1.21.11 and 26.2 hit transient TLS failures. The shifting artifacts and success of the original 1.21.11 build suggest a transport problem during dependency resolution rather than invalid coordinates. Job-4 reduced concurrency to one Gradle worker without changing the templates or relaxing TLS validation. It built 26.2; 1.21.11 still failed before compilation due to the Maven Fabric TLS handshake.

### L5

No me gusta lo de usar numeros para seleccionar version, mejor usemos un selector donde pueda usar las teclas de arriba/abajo y una flecha, puedes guiarte del proeycto de mkplugin-bin para ver como se hace, tambein puedes usar el sistema de colores que usamos ahi, para mejorar la ui y de vista bonita

The selector now uses arrow keys in a TTY and accepts the literal version through redirected input. PTY test failed against the numeric menu, then passed with the new selector and with `NO_COLOR`. `make test`: four passed. No templates changed.
