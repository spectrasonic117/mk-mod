import json
import os
from pathlib import Path
import pty
import select
import subprocess
import termios
import time
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
MENU = (
    'Project name: Minecraft version (1.21.11, 26.1.2, 26.2, 26.3): '
)
VERSION_PROMPT = 'Minecraft version (1.21.11, 26.1.2, 26.2, 26.3): '
VERSIONS = (
    ('1.21.11', '2111', '21', '0.141.7+1.21.11'),
    ('26.1.2', '261', '25', '0.155.4+26.1.2'),
    ('26.2', '262', '25', '0.161.1+26.2'),
    ('26.3', '263', '25', '0.169.0+26.3'),
)


class MkmodTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='mkmod test ')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cwd = self.root / 'projects'
        self.cwd.mkdir()

    def run_cli(self, user_input, command=(ROOT / 'mkmod',)):
        return subprocess.run(command, input=user_input, text=True,
                              capture_output=True, cwd=self.cwd, check=False)

    def assert_result(self, completed, code, stdout, stderr=''):
        self.assertEqual((completed.returncode, completed.stdout, completed.stderr),
                         (code, stdout, stderr))

    def test_arrow_keys_select_version_in_terminal(self):
        for no_color in (False, True):
            with self.subTest(no_color=no_color):
                name = 'Plain' if no_color else 'Color'
                master, slave = pty.openpty()
                self.addCleanup(os.close, master)
                self.addCleanup(os.close, slave)
                settings = termios.tcgetattr(slave)
                settings[3] &= ~termios.ECHO
                termios.tcsetattr(slave, termios.TCSANOW, settings)
                env = dict(os.environ, TERM='xterm-256color')
                if no_color:
                    env['NO_COLOR'] = '1'
                else:
                    env.pop('NO_COLOR', None)
                with subprocess.Popen([ROOT / 'mkmod'], stdin=slave, stdout=slave,
                                      stderr=subprocess.PIPE, cwd=self.cwd, env=env) as cli:
                    screen = b''

                    def wait_for(text):
                        nonlocal screen
                        deadline = time.monotonic() + 3
                        while text not in screen:
                            ready, _, _ = select.select([master], [], [], max(0, deadline - time.monotonic()))
                            self.assertTrue(ready, screen)
                            screen += os.read(master, 4096)

                    try:
                        wait_for(b'Project name: ')
                        os.write(master, f'{name}\n'.encode())
                        wait_for('▶ 1.21.11 (Yarn)'.encode())
                        self.assertNotIn(b'1) 1.21.11', screen)
                        self.assertEqual(b'\x1b[32m' in screen, not no_color)
                        os.write(master, b'\x1b[A')
                        wait_for('▶ 26.3 (Mojang)'.encode())
                        os.write(master, b'\x1b[B\x1b[B')
                        wait_for('▶ 26.1.2 (Mojang)'.encode())
                        os.write(master, b'\n')
                        wait_for(f'Created {name} (Minecraft 26.1.2).'.encode())
                        self.assertEqual(cli.wait(timeout=3), 0)
                        self.assertEqual(cli.stderr.read(), b'')
                    finally:
                        if cli.poll() is None:
                            cli.kill()
                self.assertIn('minecraft_version=26.1.2\n',
                              (self.cwd / name / 'gradle.properties').read_text())

    def test_each_version_generates_a_split_fabric_project(self):
        for choice, (version, old_id, java, fabric_api) in enumerate(VERSIONS, 1):
            with self.subTest(version=version):
                name = f'Test-Mod_{choice}'
                mod_id = f'test_mod_{choice}'
                package = f'com.spectrasonic.{mod_id}'
                project = self.cwd / name
                template = ROOT / f'template-{version}'
                self.assert_result(self.run_cli(f'{name}\n{version}\n'), 0,
                                   MENU + f'Created {name} (Minecraft {version}).\n')
                properties = dict(line.split('=', 1) for line in
                                  (project / 'gradle.properties').read_text().splitlines()
                                  if line and not line.startswith('#'))
                self.assertEqual(properties['group'], package)
                self.assertEqual(properties['minecraft_version'], version)
                self.assertEqual(properties['fabric_api_version'], fabric_api)
                self.assertEqual(properties.get('yarn_mappings'),
                                 '1.21.11+build.6' if choice == 1 else None)
                gradle = (project / 'build.gradle').read_text()
                plugin = 'net.fabricmc.fabric-loom-remap' if choice == 1 else 'net.fabricmc.fabric-loom'
                for snippet in (f"id '{plugin}'", f'"{mod_id}" {{',
                                'splitEnvironmentSourceSets()', 'sourceSet sourceSets.main',
                                'sourceSet sourceSets.client', f'it.options.release = {java}'):
                    self.assertIn(snippet, gradle)
                self.assertEqual('mappings "net.fabricmc:yarn:' in gradle, choice == 1)
                self.assertIn(f"rootProject.name = '{mod_id}'", (project / 'settings.gradle').read_text())
                self.assertTrue((project / 'README.md').read_text().startswith(f'# {name}\n'))
                descriptor = json.loads((project / 'src/main/resources/fabric.mod.json').read_text())
                self.assertEqual((descriptor['id'], descriptor['name'], descriptor['environment']),
                                 (mod_id, name, '*'))
                self.assertEqual(descriptor['version'], '${version}')
                self.assertEqual(descriptor['depends']['java'], f'>={java}')
                self.assertEqual(descriptor['depends']['minecraft'], json.loads(
                    (template / 'src/main/resources/fabric.mod.json').read_text())['depends']['minecraft'])
                self.assertEqual(descriptor['entrypoints'], {
                    'main': [f'{package}.ModMain'], 'client': [f'{package}.client.ModClient'],
                })
                self.assertEqual(descriptor['mixins'], [f'{mod_id}.mixins.json', {
                    'config': f'{mod_id}.client.mixins.json', 'environment': 'client',
                }])
                for source_set, cls, suffix in (('main', 'ModMain', ''), ('client', 'ModClient', '.client')):
                    source = project / f'src/{source_set}'
                    java_file = source / 'java' / (package + suffix).replace('.', '/') / f'{cls}.java'
                    self.assertIn(f'package {package}{suffix};', java_file.read_text())
                    self.assertIn(f'class {cls} ', java_file.read_text())
                    if not suffix:
                        self.assertIn(f'MOD_ID = "{mod_id}"', java_file.read_text())
                    mixin = json.loads((source / 'resources' / f'{mod_id}{suffix}.mixins.json').read_text())
                    self.assertEqual(mixin['package'], f'{package}{suffix}.mixin')
                    mixin_cls = 'ExampleClientMixin' if suffix else 'ExampleMixin'
                    self.assertIn(f'package {mixin["package"]};',
                                  (java_file.parent / 'mixin' / f'{mixin_cls}.java').read_text())
                    self.assertFalse((source / 'resources' / f'{old_id}{suffix}.mixins.json').exists())
                self.assertEqual(descriptor['icon'], f'assets/{mod_id}/icon.png')
                self.assertEqual((project / 'src/main/resources' / descriptor['icon']).read_bytes(),
                                 (template / f'src/main/resources/assets/{old_id}/icon.png').read_bytes())
                for path in ('gradle/wrapper/gradle-wrapper.jar', 'gradle/wrapper/gradle-wrapper.properties',
                             'gradlew.bat', '.github/workflows/build.yml', '.gitignore', '.gitattributes', 'LICENSE'):
                    self.assertEqual((project / path).read_bytes(), (template / path).read_bytes())
                self.assertTrue(os.access(project / 'gradlew', os.X_OK))

    def test_name_and_version_arguments_skip_their_prompts(self):
        self.assert_result(self.run_cli('', (ROOT / 'mkmod', 'Arg-Mod', '26.3')), 0,
                           'Created Arg-Mod (Minecraft 26.3).\n')
        self.assert_result(self.run_cli('26.2\n', (ROOT / 'mkmod', 'Half-Mod')), 0,
                           VERSION_PROMPT + 'Created Half-Mod (Minecraft 26.2).\n')
        self.assertIn('minecraft_version=26.3\n',
                      (self.cwd / 'Arg-Mod' / 'gradle.properties').read_text())
        self.assertIn('minecraft_version=26.2\n',
                      (self.cwd / 'Half-Mod' / 'gradle.properties').read_text())

    def test_installed_command_uses_copied_templates(self):
        source = self.root / 'checkout'
        source.mkdir()
        from shutil import copy2, copytree
        for file in ('Makefile', 'mkmod'):
            if (ROOT / file).exists():
                copy2(ROOT / file, source / file)
        for version, *_ in VERSIONS:
            copytree(ROOT / f'template-{version}', source / f'template-{version}')
        prefix = self.root / 'local prefix'
        result = subprocess.run(['make', 'install', f'PREFIX={prefix}'], cwd=source,
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        source.rename(self.root / 'old checkout')
        for choice, (version, *_) in enumerate(VERSIONS, 1):
            name = f'Installed-{choice}'
            self.assert_result(self.run_cli(f'{name}\n{version}\n', (prefix / 'bin/mkmod',)), 0,
                               MENU + f'Created {name} (Minecraft {version}).\n')
            self.assertIn(f'minecraft_version={version}\n',
                          (self.cwd / name / 'gradle.properties').read_text())

    def test_rejected_input_does_not_write(self):
        destination = self.cwd / 'Existing'
        destination.mkdir()
        marker = destination / 'keep.txt'
        marker.write_text('keep\n')
        for user_input, command, prompt, message in (
            ('../Outside\n', (), 'Project name: ', 'Invalid project name; run mkmod --help for naming rules.'),
            ('Class\n', (), 'Project name: ', 'The project name becomes a reserved Java word.'),
            ('Test-Mod\n2\n', (), MENU, 'Invalid Minecraft version selection.'),
            ('Test-Mod\n', (), MENU, 'No Minecraft version selected.'),
            ('Existing\n1.21.11\n', (), MENU, 'Destination already exists: Existing'),
            ('', ('../Outside', '26.3'), '', 'Invalid project name; run mkmod --help for naming rules.'),
            ('', ('Class', '26.3'), '', 'The project name becomes a reserved Java word.'),
            ('', ('Arg-Mod', '2'), '', 'Invalid Minecraft version selection.'),
            ('', ('Arg-Mod', '26.3', 'extra'), '', 'Unexpected arguments; run mkmod --help.'),
            ('', ('Existing', '26.3'), '', 'Destination already exists: Existing'),
        ):
            with self.subTest(input=user_input, args=command):
                self.assert_result(self.run_cli(user_input, (ROOT / 'mkmod', *command)), 1,
                                   prompt, f'mkmod: {message}\n')
                self.assertEqual(list(self.root.iterdir()), [self.cwd])
                self.assertEqual(list(self.cwd.iterdir()), [destination])
                self.assertEqual(list(destination.iterdir()), [marker])
                self.assertEqual(marker.read_text(), 'keep\n')


if __name__ == '__main__':
    unittest.main()
