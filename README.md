# mkmod — Fabric project generator

Create a Minecraft Java mod from a local, version-specific Fabric template. The generator is Bash; Python 3 is only needed to run the tests.

## Install and run

From this directory:

```sh
make install
export PATH="$HOME/.local/bin:$PATH"
```

Then run `mkmod` from the directory where the project should be created. Run `mkmod My-Mod 26.3` to skip both prompts, or `mkmod My-Mod` to be asked only for the Minecraft version. With no arguments, enter a name, move the `▶` marker with **↑ / ↓**, and press **Enter** to confirm the Minecraft version. Set `NO_COLOR=1` to keep the selector without colors. You can also run `./mkmod` from this checkout without installing.

For scripted use, pass everything as arguments: `mkmod My-Mod 26.3`. If you omit the version and stdin is not a terminal, it is read as one line: `printf '26.3\n' | mkmod My-Mod`.

`make install` copies the command into `~/.local/bin` and the four templates into `~/.local/share/mkmod`. The installed command does not need the checkout or network access to generate a project. Use `make install PREFIX=/absolute/path` to install elsewhere.

The folder and display name preserve your input. Use 2–64 ASCII letters, digits, hyphens or underscores, starting with a letter. The mod ID and the package suffix are lowercase with hyphens replaced by underscores: `My-Mod` becomes `my_mod` and `com.spectrasonic.my_mod`. Java reserved words and existing destinations are rejected.

## Build the generated project

| Minecraft | Development names | Java target |
| --- | --- | --- |
| 1.21.11 | Yarn, with Loom remapping | 21 |
| 26.1.2, 26.2, 26.3 | Mojang names shipped with Minecraft, without remapping | 25 |

From the generated folder, run `./gradlew build` with an appropriate JDK. The first build downloads Gradle and dependencies. Loom keeps common code and code safe on the dedicated server in `src/main`, and client-only code in `src/client`. The templates load on both sides; split sources do not make a mod server-only. For dedicated-server-only behavior, use a `server` entrypoint in `fabric.mod.json` and avoid client dependencies in it.

Run `make test` to verify generation and installation in temporary directories.
