"""Offline contracts: parse inline inventory, exercise gates with inert fixtures only."""
from __future__ import annotations

import ast
import hashlib
import io
import json
import pathlib
import re
import textwrap
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / '.github/workflows/r6-c2-toolchain-probe.yml'
TEXT = WORKFLOW.read_text(encoding='utf-8')
SCRIPT = textwrap.dedent(TEXT.split('        run: |\n', 1)[1].split('      - uses:', 1)[0])
TREE = ast.parse(SCRIPT)


def function(name, namespace):
    node = next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(
        compile(ast.Module(body=[node], type_ignores=[]), '<inventory-function>', 'exec'), namespace
    )
    return namespace[name]


def fixture():
    return {
        'R6_INPUTS': json.dumps({'target_sha': 'a' * 40, 'confirm_metadata_only': True}),
        'GITHUB_EVENT_NAME': 'workflow_dispatch', 'GITHUB_REPOSITORY': 'sssssssssh/ssh_stock',
        'GITHUB_REF': 'refs/heads/master', 'GITHUB_SHA': 'a' * 40,
        'GITHUB_RUN_ID': '123', 'GITHUB_RUN_ATTEMPT': '1', 'R6_LABEL': 'ubuntu-24.04',
    }


def gate(env, platform='linux'):
    namespace = dict(e=env, re=re, json=json, sys=types.SimpleNamespace(platform=platform))
    function('require', namespace)
    start = next(i for i, n in enumerate(TREE.body) if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'values' for t in n.targets))
    end = next(i for i, n in enumerate(TREE.body) if isinstance(n, ast.Assign)
               and any(isinstance(t, ast.Name) and t.id == 'r' for t in n.targets))
    exec(
        compile(ast.Module(body=TREE.body[start:end], type_ignores=[]), '<dispatch-gate>', 'exec'),
        namespace,
    )


def collection_status(receipt):
    node = next(n for n in TREE.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name)
                        and t.value.id == 'r' and isinstance(t.slice, ast.Constant)
                        and t.slice.value == 'collection_status' for t in n.targets))
    exec(
        compile(ast.Module(body=[node], type_ignores=[]), '<receipt-status>', 'exec'),
        {'r': receipt}
    )
    return receipt['collection_status']


class ToolchainProbeContract(unittest.TestCase):
    def test_inline_python_parses(self):
        self.assertTrue(TREE.body)
        self.assertEqual(TEXT.count('        run: |\n'), 1)

    def test_only_manual_trigger(self):
        trigger = TEXT.split('on:\n', 1)[1].split('permissions:', 1)[0]
        self.assertEqual(re.findall(r'^  ([a-z_]+):$', trigger, re.M), ['workflow_dispatch'])
        self.assertIn('type: boolean\n        default: false', trigger)

    def test_positive_dispatch_fixture(self):
        gate(fixture())

    def test_positive_windows_dispatch_fixture(self):
        env = fixture()
        env['R6_LABEL'] = 'windows-2022'
        gate(env, platform='win32')

    def test_platform_label_mismatch_rejected(self):
        for platform, label in (('linux', 'windows-2022'), ('win32', 'ubuntu-24.04')):
            with self.subTest(platform=platform, label=label), self.assertRaises(ValueError):
                env = fixture()
                env['R6_LABEL'] = label
                gate(env, platform=platform)

    def test_ubuntu_openssl_package_inventory_uses_libssl3t64(self):
        package_loop = next(n for n in ast.walk(TREE) if isinstance(n, ast.For)
                            and isinstance(n.target, ast.Name) and n.target.id == 'package')
        packages = ast.literal_eval(package_loop.iter)
        self.assertIn('libssl3t64', packages)
        self.assertNotIn('libssl3', packages)

    def package_fixture(self, result):
        calls = []

        def fake_run(argv, **kwargs):
            calls.append(argv)
            self.assertEqual(kwargs['timeout'], 10)
            self.assertFalse(kwargs['check'])
            if isinstance(result, Exception):
                raise result
            return result

        namespace = dict(r=dict(observations={}, commands={}, missing=[]), re=re,
                         e={}, os=types.SimpleNamespace(devnull='null'),
                         subprocess=types.SimpleNamespace(
                             run=fake_run, TimeoutExpired=TimeoutError))
        function('valid_debian_version', namespace)
        function('scalar', namespace)
        function('query', namespace)
        loop = next(n for n in ast.walk(TREE) if isinstance(n, ast.For)
                    and isinstance(n.target, ast.Name) and n.target.id == 'package')
        exec(
            compile(ast.Module(body=[loop], type_ignores=[]), '<package-fixture>', 'exec'),
            namespace
        )
        return namespace['r'], calls

    def test_package_queries_collect_exact_versions(self):
        version = '1:3.0.13-0ubuntu3.6~esm1'
        receipt, calls = self.package_fixture(types.SimpleNamespace(
            returncode=0, stdout=version.encode(), stderr=b''))
        packages = ('gcc', 'gcc-13', 'binutils', 'libssl-dev', 'libssl3t64', 'openssl', 'pkgconf')
        self.assertEqual(calls, [['dpkg-query', '-W', '-f=${Version}', p] for p in packages])
        self.assertEqual(receipt['missing'], [])
        self.assertEqual(collection_status(receipt), 'COLLECTED_UNREVIEWED')
        for package in packages:
            self.assertEqual(receipt['observations']['package_' + package]['value'], version)
            self.assertEqual(receipt['commands']['package_' + package]['outcome'], 'OBSERVED')

    def test_package_failures_remain_missing(self):
        for result in (types.SimpleNamespace(returncode=1, stdout=b'', stderr=b'not installed'),
                       types.SimpleNamespace(returncode=0, stdout=b'', stderr=b''),
                       types.SimpleNamespace(returncode=0, stdout=b'/private/path', stderr=b''),
                       types.SimpleNamespace(returncode=0, stdout=b'x:3.0~rc1', stderr=b''),
                       types.SimpleNamespace(returncode=0, stdout=b'x' * 16385, stderr=b''),
                       TimeoutError()):
            with self.subTest(result=type(result).__name__):
                receipt, _ = self.package_fixture(result)
                self.assertIn('package_libssl3t64', receipt['missing'])
                self.assertNotIn('package_libssl3', receipt['observations'])
                self.assertEqual(
                    receipt['observations']['package_libssl3t64']['value'], 'UNAVAILABLE')
                self.assertEqual(collection_status(receipt), 'INCOMPLETE')

    def test_debian_version_field_accepts_epoch_and_tilde(self):
        namespace = dict(r=dict(observations={}, missing=[]), re=re)
        function('valid_debian_version', namespace)
        scalar = function('scalar', namespace)
        for version in ('1:3.0.13-0ubuntu3.6~esm1', '3.0.13-0ubuntu3.6',
                        '2:1.0~rc1+dfsg-2ubuntu1', '13.3.0', '1.0-1~bpo'):
            with self.subTest(version=version):
                scalar('package', version, 'fixture', debian_version=True)
                self.assertEqual(namespace['r']['observations']['package']['value'], version)
                self.assertNotIn('package', namespace['r']['missing'])
        scalar('ordinary', '1:3.0~rc1', 'fixture')
        self.assertEqual(namespace['r']['observations']['ordinary']['value'], 'UNAVAILABLE')

    def test_debian_version_field_rejects_invalid_or_unsafe_tokens(self):
        for value in (None, 12, '', '/home/private', 'C:\\Users\\private', '../1.0',
                      '1/2', '1\\2', '1\n2', '1\r2', '1\t2', '1\x002', '1\x1b2',
                      '1' * 161, 'abc', 'x:1.0', ':1.0', '1:', '1.0-',
                      '1:3:0.13', '1:3.0:foo', '1::3.0',
                      '1.0-1:2', '1:1.0-1:2', '1.0 2', '1.0;echo', '1.0_2', '1.0$X'):
            with self.subTest(value=repr(value)):
                namespace = dict(r=dict(observations={}, missing=[]), re=re)
                function('valid_debian_version', namespace)
                scalar = function('scalar', namespace)
                scalar('package', value, 'fixture', debian_version=True)
                self.assertEqual(namespace['r']['observations']['package']['value'], 'UNAVAILABLE')
                self.assertIn('package', namespace['r']['missing'])

    def architecture_fixture(self, platform, machine):
        calls = []

        def fake_machine():
            calls.append('machine')
            return machine

        namespace = dict(r=dict(image={}, observations={}, missing=[]), re=re,
                         sys=types.SimpleNamespace(platform=platform),
                         platform=types.SimpleNamespace(machine=fake_machine))
        function('scalar', namespace)
        start = next(i for i, n in enumerate(TREE.body) if isinstance(n, ast.Expr)
                     and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name)
                     and n.value.func.id == 'scalar'
                     and n.value.args[0].value == 'runner_architecture')
        end = next(i for i, n in enumerate(TREE.body)
                   if isinstance(n, ast.FunctionDef) and n.name == 'query')
        exec(compile(ast.Module(body=TREE.body[start:end], type_ignores=[]),
                     '<architecture-fixture>', 'exec'), namespace)
        self.assertEqual(calls, ['machine'])
        collection_status(namespace['r'])
        return json.loads(json.dumps(namespace['r']))

    def test_linux_architecture_is_observed_in_receipt_image(self):
        receipt = self.architecture_fixture('linux', 'x86_64')
        self.assertEqual(receipt['observations']['runner_architecture']['value'], 'x86_64')
        self.assertIn(
            'platform.machine()', receipt['observations']['runner_architecture']['provenance'])
        self.assertEqual(receipt['image']['runner_architecture'], 'x86_64')
        self.assertEqual(receipt['missing'], [])
        self.assertEqual(receipt['collection_status'], 'COLLECTED_UNREVIEWED')

    def test_windows_architecture_is_observed_in_receipt_image(self):
        receipt = self.architecture_fixture('win32', 'AMD64')
        self.assertEqual(receipt['observations']['runner_architecture']['value'], 'AMD64')
        self.assertEqual(receipt['image']['runner_architecture'], 'AMD64')
        self.assertEqual(receipt['missing'], [])
        self.assertEqual(receipt['collection_status'], 'COLLECTED_UNREVIEWED')

    def test_missing_or_unsafe_architecture_fails_closed(self):
        for platform in ('linux', 'win32'):
            for machine in (None, '', 'x86/64', 'x86\\64', 'AMD64\n', 'x\x00y', 'x' * 161):
                with self.subTest(platform=platform, machine=repr(machine)):
                    receipt = self.architecture_fixture(platform, machine)
                    self.assertEqual(
                        receipt['observations']['runner_architecture']['value'], 'UNAVAILABLE')
                    self.assertEqual(receipt['image']['runner_architecture'], 'UNAVAILABLE')
                    self.assertEqual(receipt['missing'], ['runner_architecture'])
                    self.assertEqual(receipt['collection_status'], 'INCOMPLETE')

    def test_unsupported_architecture_preserves_real_token_and_fails_closed(self):
        for platform, machine in (('linux', 'aarch64'), ('win32', 'ARM64'),
                                  ('linux', 'unknown'), ('win32', 'unknown'),
                                  ('linux', 'AMD64'), ('win32', 'x86_64')):
            with self.subTest(platform=platform, machine=machine):
                receipt = self.architecture_fixture(platform, machine)
                self.assertEqual(receipt['observations']['runner_architecture']['value'], machine)
                self.assertEqual(receipt['image']['runner_architecture'], machine)
                self.assertEqual(receipt['missing'], ['unsupported_architecture'])
                self.assertEqual(receipt['collection_status'], 'INCOMPLETE')

    def sdk_fixture(self, files):
        # In-memory files exercise selection and the real hashing function; no host I/O.
        class MemoryPath:
            def __init__(self, path):
                self.path = path.path if isinstance(path, MemoryPath) else str(path)

            def __truediv__(self, part):
                return MemoryPath(self.path + '/' + str(part))

            def is_file(self):
                return self.path in files

            def stat(self):
                return types.SimpleNamespace(st_size=len(files[self.path]))

            def open(self, mode):
                self_outer.assertEqual(mode, 'rb')
                return io.BytesIO(files[self.path])

        self_outer = self
        namespace = dict(r=dict(files={}, missing=[]), hashlib=hashlib,
                         pathlib=types.SimpleNamespace(Path=MemoryPath),
                         subprocess=types.SimpleNamespace(TimeoutExpired=TimeoutError))
        select = function('select_sdk_bcrypt_header', namespace)
        fingerprint = function('fingerprint', namespace)
        selected = select(MemoryPath('kits'), '10.0.12345.0')
        fingerprint('sdk_bcrypt_header', selected, 'selected installed SDK artifact')
        return selected, namespace['r']

    def test_sdk_header_prefers_shared_and_fingerprints_selected_bytes(self):
        path = 'kits/Include/10.0.12345.0/shared/bcrypt.h'
        selected, receipt = self.sdk_fixture({path: b'shared fixture',
            'kits/Include/10.0.12345.0/um/bcrypt.h': b'other fixture'})
        self.assertEqual(selected.path, path)
        self.assertEqual(receipt['files']['sdk_bcrypt_header']['sha256'],
                         hashlib.sha256(b'shared fixture').hexdigest())
        self.assertEqual(receipt['files']['sdk_bcrypt_header']['status'], 'OBSERVED')
        self.assertEqual(receipt['missing'], [])
        self.assertEqual(collection_status(receipt), 'COLLECTED_UNREVIEWED')

    def test_sdk_header_fallback_fingerprints_existing_um(self):
        path = 'kits/Include/10.0.12345.0/um/bcrypt.h'
        selected, receipt = self.sdk_fixture({path: b'fallback fixture'})
        self.assertEqual(selected.path, path)
        self.assertEqual(receipt['files']['sdk_bcrypt_header']['sha256'],
                         hashlib.sha256(b'fallback fixture').hexdigest())
        self.assertEqual(receipt['missing'], [])
        self.assertEqual(collection_status(receipt), 'COLLECTED_UNREVIEWED')

    def test_sdk_header_both_missing_records_no_fabricated_hash(self):
        selected, receipt = self.sdk_fixture({
            'kits/Include/10.0.99999.0/shared/bcrypt.h': b'wrong SDK'})
        self.assertIsNone(selected)
        self.assertEqual(receipt['files']['sdk_bcrypt_header']['status'], 'UNAVAILABLE')
        self.assertIsNone(receipt['files']['sdk_bcrypt_header']['sha256'])
        self.assertIn('sdk_bcrypt_header', receipt['missing'])
        self.assertEqual(collection_status(receipt), 'INCOMPLETE')

    def test_sdk_inventory_uses_selection_helper(self):
        entries = [value for n in ast.walk(TREE) if isinstance(n, ast.Dict)
                   for key, value in zip(n.keys, n.values, strict=True)
                   if isinstance(key, ast.Constant) and key.value == 'sdk_bcrypt_header']
        self.assertEqual(len(entries), 1)
        self.assertEqual(ast.unparse(entries[0]), 'select_sdk_bcrypt_header(kits, sdk)')

    def test_reject_event_repo_ref_and_sha_mutations(self):
        for key, value in (
            ('GITHUB_EVENT_NAME', 'push'), ('GITHUB_EVENT_NAME', 'pull_request_target'),
            ('GITHUB_REPOSITORY', 'attacker/ssh_stock'), ('GITHUB_REF', 'refs/heads/other'),
            ('GITHUB_SHA', 'A' * 40), ('GITHUB_SHA', 'a' * 39),
            ('GITHUB_SHA', 'b' * 40), ('GITHUB_RUN_ID', '0'), ('GITHUB_RUN_ATTEMPT', '-1'),
            ('R6_LABEL', 'windows-2022'),
        ):
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                env = fixture()
                env[key] = value
                gate(env)

    def test_confirmation_requires_json_boolean_true(self):
        for value in (False, 'true', 'false', 1, None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                env = fixture()
                env['R6_INPUTS'] = json.dumps(
                    dict(target_sha='a' * 40, confirm_metadata_only=value))
                gate(env)

    def test_input_shape_and_requested_sha(self):
        for values in ({}, dict(target_sha='b' * 40, confirm_metadata_only=True),
                       dict(target_sha='a' * 40, confirm_metadata_only=True, extra=True)):
            with self.subTest(values=values), self.assertRaises((ValueError, KeyError)):
                env = fixture()
                env['R6_INPUTS'] = json.dumps(values)
                gate(env)

    def test_no_checkout_or_repository_execution(self):
        self.assertNotIn('actions/checkout', TEXT)
        self.assertNotIn('runpy', SCRIPT)
        self.assertNotIn('importlib', SCRIPT)
        self.assertNotIn('require_reviewed_runner_pins', SCRIPT)
        actions = re.findall(r'uses: (\S+)', TEXT)
        self.assertEqual(
            actions, ['actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'] * 2)

    def test_read_only_permissions_and_time_bound(self):
        self.assertEqual(re.findall(r'^\s+contents: (\S+)', TEXT, re.M), ['read', 'read'])
        self.assertNotRegex(TEXT, r'(?i)(secrets\.|id-token|contents: write|environment:)')
        self.assertIn('runner: [ubuntu-24.04, windows-2022]', TEXT)
        self.assertEqual(re.findall(r'timeout-minutes: (\d+)', TEXT), ['5'])

    def test_subprocess_call_allowlist_and_timeouts(self):
        calls = [n for n in ast.walk(TREE) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
                 and n.func.value.id == 'subprocess']
        self.assertEqual(len(calls), 2)
        for call in calls:
            self.assertEqual(call.func.attr, 'run')
            self.assertEqual(next(k.value.value for k in call.keywords if k.arg == 'timeout'), 10)
            self.assertFalse(any(k.arg == 'shell' for k in call.keywords))
        # Every inline query call has a fixed metadata-only operation identifier.
        for token in ('-dumpfullversion', '-dumpversion', '-print-prog-name=ld',
                      "['ld', '--version']", 'dpkg-query', '--modversion', '-providers',
                      'FileVersionInfo'):
            if token == "['ld', '--version']":
                token = "[ld or 'ld', '--version']"
            self.assertIn(token, SCRIPT)
        for forbidden in ('-std=', '/std:', '/OUT:', '-o ', 'pip', 'apt-get', 'choco',
                          'docker', 'pytest', 'cmake', 'VsDevCmd', 'vcvars', 'Invoke-Expression'):
            self.assertNotIn(forbidden, SCRIPT)

    def test_receipt_binding_and_permanent_review_status(self):
        assign = next(n for n in TREE.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == 'r' for t in n.targets))
        fields = {k.arg: k.value for k in assign.value.keywords}
        self.assertEqual(fields['status'].value, 'UNREVIEWED')
        self.assertEqual(fields['failure_code'].value, 'PIN_REVIEW_REQUIRED')
        self.assertEqual(fields['pin_approval'].value, 'NOT_GRANTED')
        for key in ('requested_sha', 'dispatch_sha', 'run_id', 'attempt', 'image',
                    'commands', 'observations', 'files', 'missing',
                    'independent_official_image_comparison'):
            self.assertIn(key, fields)
        self.assertNotRegex(SCRIPT, r"r\[['\"](?:status|failure_code|pin_approval)['\"]\]\s*=")
        self.assertNotIn('C2_BUILD_AND_BOUNDED_TESTS_PASS', TEXT)

    def test_scalar_sanitization_rejects_paths_and_missing_versions(self):
        namespace = dict(r=dict(observations={}, missing=[]), re=re)
        scalar = function('scalar', namespace)
        for value in (None, '', '/home/private/secret', 'C:\\Users\\private', 'x\ny', 'x' * 161):
            scalar('version', value, 'fixture')
            self.assertEqual(namespace['r']['observations']['version']['value'], 'UNAVAILABLE')
        scalar('exact', '19.44.35222.0', 'actual file metadata')
        self.assertEqual(namespace['r']['observations']['exact']['value'], '19.44.35222.0')

    def test_query_fail_closed_fixtures_never_execute_commands(self):
        class Timeout(Exception):
            pass

        for result in (types.SimpleNamespace(returncode=1, stdout=b'', stderr=b''),
                       types.SimpleNamespace(returncode=0, stdout=b'x' * 16385, stderr=b''),
                       Timeout()):
            def fake_run(*args, result=result, **kwargs):
                self.assertEqual(kwargs['timeout'], 10)
                if isinstance(result, Exception):
                    raise result
                return result
            namespace = dict(r=dict(commands={}, missing=[]), e={},
                             os=types.SimpleNamespace(devnull='null'),
                             subprocess=types.SimpleNamespace(run=fake_run, TimeoutExpired=Timeout))
            query = function('query', namespace)
            self.assertEqual(query('fixture', ['inert']), '')
            self.assertIn('fixture', namespace['r']['missing'])

    def test_platform_evidence_and_no_runtime_version_inference(self):
        for token in ('ImageOS', 'ImageVersion', 'selected_toolset', 'selected_sdk',
                      'cl_file_version', 'link_file_version', 'sdk_bcrypt_import_library',
                      'os_cng_runtime', 'OS runtime, NOT SDK or compiler evidence',
                      'libcrypto.so.3', 'evp.h', 'openssl.pc', 'default_provider_reported_version',
                      'hashlib.sha256()', '128 * 1024 * 1024', '1024 * 1024'):
            self.assertIn(token, SCRIPT)
        self.assertNotIn('19.52.37029', SCRIPT)
        self.assertIn('actual selected binary FileVersionInfo; never VC runtime inference', SCRIPT)

    def test_bounded_narrow_partial_artifact(self):
        self.assertIn('len(payload) <= 65536', SCRIPT)
        self.assertIn("if r['missing']:", SCRIPT)
        self.assertIn("raise SystemExit('METADATA_INCOMPLETE_PIN_REVIEW_REQUIRED')", SCRIPT)
        self.assertIn("if: always() && steps.inventory.outputs.receipt != ''", TEXT)
        self.assertIn('path: ${{ steps.inventory.outputs.receipt }}', TEXT)
        self.assertNotIn('**', TEXT)
        self.assertIn('retention-days: 7', TEXT)
        self.assertLess(
            SCRIPT.index("require(e['GITHUB_REPOSITORY']"), SCRIPT.index('subprocess.run'))
        self.assertLess(
            SCRIPT.index("require(values['confirm_metadata_only'] is True)"),
            SCRIPT.index('base.mkdir()'))



# v1 contracts above continue to exercise the original emitter. v2 is a separate
# artifact and is intentionally never accepted by the unchanged native v1 parser.
SELECTED_SCRIPT = textwrap.dedent(
    TEXT.split('        run: |-\n', 1)[1].split('      - uses:', 1)[0])
SELECTED_TREE = ast.parse(SELECTED_SCRIPT)


class SelectedMemory:
    """Tiny inert filesystem: no host file, environment or process is consulted."""

    def __init__(self, platform):
        self.pure = pathlib.PureWindowsPath if platform == 'windows' else pathlib.PurePosixPath
        self.files, self.aliases, self.writes = {}, {}, {}
        outer = self

        class Path:
            def __init__(self, value):
                self.p = value.p if isinstance(value, Path) else outer.pure(value)

            def __str__(self):
                return str(self.p)

            def __hash__(self):
                return hash(self.p)

            def __eq__(self, other):
                return isinstance(other, Path) and self.p == other.p

            def __truediv__(self, other):
                return Path(self.p / other)

            @property
            def parent(self):
                return Path(self.p.parent)

            def is_absolute(self):
                return self.p.is_absolute()

            def resolve(self, strict=False):
                value = outer.aliases.get(str(self), str(self))
                result = Path(value)
                if strict and not (result.is_file() or result.is_dir()):
                    raise FileNotFoundError('synthetic missing')
                return result

            def relative_to(self, root):
                return self.p.relative_to(root.p)

            def is_relative_to(self, root):
                return self.p.is_relative_to(root.p)

            def is_file(self):
                return str(self) in outer.files

            def is_dir(self):
                return any(outer.pure(p).is_relative_to(self.p) and outer.pure(p) != self.p
                           for p in outer.files)

            def is_symlink(self):
                return str(self) in outer.aliases

            def exists(self):
                return self.is_file() or self.is_dir()

            def stat(self):
                return types.SimpleNamespace(st_size=len(outer.files[str(self)]))

            def open(self, mode):
                if mode != 'rb':
                    raise AssertionError('Only metadata reads allowed')
                return io.BytesIO(outer.files[str(self)])

            def read_bytes(self):
                return outer.files[str(self)]

            def read_text(self, encoding='utf-8'):
                return self.read_bytes().decode(encoding)

            def mkdir(self):
                if 'r6-selected-toolchain-' not in str(self):
                    raise AssertionError('Unexpected metadata output directory')

            def write_bytes(self, value):
                if self.p.name != 'receipt.json' or 'r6-selected-toolchain-' not in str(self):
                    raise AssertionError('Unexpected output file')
                outer.writes[str(self)] = value

        self.Path = Path

    def put(self, path, data=b'synthetic-metadata-file'):
        self.files[str(self.pure(path))] = data
        return self.Path(path)

    def alias(self, path, target):
        self.aliases[str(self.pure(path))] = str(self.pure(target))


class SelectedProbeBehavior(unittest.TestCase):
    """Execute actual v2 Python with all process and filesystem effects mocked."""

    def run_selected(self, platform='linux', mutation=None, failure=None):
        import contextlib
        import os
        import subprocess
        from unittest import mock

        memory = SelectedMemory(platform)
        root = '/runner' if platform == 'linux' else 'C:/runner'
        env = dict(fixture(), RUNNER_TEMP=root, GITHUB_OUTPUT='memory-output')
        env.update(R6_LABEL='ubuntu-24.04' if platform == 'linux' else 'windows-2022')
        env['R6_V1_RECEIPT'] = str(memory.pure(root) / 'r6-toolchain-123-1/receipt.json')
        old = dict(schema=1, status='UNREVIEWED', purpose='METADATA_ONLY',
                   pin_approval='NOT_GRANTED',
                   native_build='NOT_RUN', collection_status='COLLECTED_UNREVIEWED', missing=[],
                   requested_sha='a' * 40, dispatch_sha='a' * 40, run_id='123', attempt='1',
                   runner_label=env['R6_LABEL'],
                   image={'runner_architecture': 'x86_64' if platform == 'linux' else 'AMD64'},
                   observations={}, files={})
        outputs, calls = {}, []

        def artifact(name, path):
            memory.put(path, ('synthetic:' + name).encode())
            old['files'][name] = dict(
                status='OBSERVED',
                sha256=hashlib.sha256(memory.files[str(memory.pure(path))]).hexdigest())

        def observation(name, value):
            old['observations'][name] = dict(value=value)

        if platform == 'linux':
            for name, value in (('gcc_exact', '13.3.0'), ('linker_exact', '2.42'),
                                ('openssl_pkgconfig', '3.0.13')):
                observation(name, value)
            for name, path in (('gcc', '/usr/bin/x86_64-linux-gnu-gcc-13'),
                               ('linker', '/usr/bin/x86_64-linux-gnu-ld.bfd'),
                               ('evp_header', '/usr/include/openssl/evp.h'),
                               ('openssl_version_header', '/usr/include/openssl/opensslv.h'),
                               ('libcrypto', '/usr/lib/x86_64-linux-gnu/libcrypto.so.3'),
                               ('libssl', '/usr/lib/x86_64-linux-gnu/libssl.so.3'),
                               ('openssl_pc', '/usr/lib/x86_64-linux-gnu/pkgconfig/openssl.pc')):
                artifact(name, path)
            for name in ('libssl', 'libcrypto'):
                memory.put('/usr/lib/x86_64-linux-gnu/pkgconfig/' + name + '.pc')
                memory.alias('/usr/lib/x86_64-linux-gnu/' + name + '.so',
                             '/usr/lib/x86_64-linux-gnu/' + name + '.so.3')
            memory.alias('/usr/bin/gcc', '/usr/bin/x86_64-linux-gnu-gcc-13')
            memory.alias('/usr/bin/ld', '/usr/bin/x86_64-linux-gnu-ld.bfd')
            memory.put('/usr/bin/pkgconf')
            memory.alias('/usr/bin/pkg-config', '/usr/bin/pkgconf')
            gcc = '/usr/bin/x86_64-linux-gnu-gcc-13'
            ld, pkg = '/usr/bin/x86_64-linux-gnu-ld.bfd', '/usr/bin/pkgconf'
            outputs.update({(gcc, '-print-prog-name=ld'): 'ld',
                            (gcc, '--version'): (
                                'x86_64-linux-gnu-gcc-13 '
                                '(Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0\nCopyright'),
                            (gcc, '-dumpmachine'): 'x86_64-linux-gnu',
                            (ld, '--version'): 'GNU ld (GNU Binutils for Ubuntu) 2.42\nCopyright',
                            (pkg, '--cflags', 'openssl'): '',
                            (pkg, '--libs', 'openssl'): '-lssl -lcrypto'})
            for name in ('openssl', 'libssl', 'libcrypto'):
                outputs[(pkg, '--modversion', name)] = '3.0.13'
                outputs[(pkg, '--path', name)] = (
                    '/usr/lib/x86_64-linux-gnu/pkgconfig/' + name + '.pc')
                for key, value in (('includedir', '/usr/include'),
                                   ('libdir', '/usr/lib/x86_64-linux-gnu'),
                                   ('pcfiledir', '/usr/lib/x86_64-linux-gnu/pkgconfig')):
                    outputs[(pkg, '--variable=' + key, name)] = value
            selection = None
        else:
            env.update({'ProgramFiles(x86)': 'C:/Programs32', 'ProgramFiles': 'C:/Programs64',
                        'SystemRoot': 'C:/Windows', 'TEMP': 'C:/runner', 'TMP': 'C:/runner'})
            memory.put('C:/Windows/System32/cmd.exe')
            vs = memory.pure('C:/Programs64/Microsoft Visual Studio/2022/Enterprise')
            kits = memory.pure('C:/Programs32/Windows Kits/10')
            base = vs / 'VC/Tools/MSVC/14.44.35207'
            sdk = '10.0.26100.0'
            for name, value in (('visual_studio_exact', '17.14.37906.3'),
                                ('selected_toolset', '14.44.35207'), ('selected_sdk', sdk)):
                observation(name, value)
            for name, path in (('cl', base / 'bin/Hostx64/x64/cl.exe'),
                               ('link', base / 'bin/Hostx64/x64/link.exe'),
                               ('toolset_selection',
                                vs / 'VC/Auxiliary/Build/Microsoft.VCToolsVersion.default.txt'),
                               ('msvc_header', base / 'include/vcruntime.h'),
                               ('msvc_library', base / 'lib/x64/libcmt.lib'),
                               ('sdk_bcrypt_header', kits / 'Include' / sdk / 'shared/bcrypt.h'),
                               ('sdk_windows_header', kits / 'Include' / sdk / 'um/Windows.h'),
                               ('sdk_bcrypt_import_library',
                                kits / 'Lib' / sdk / 'um/x64/bcrypt.lib'),
                               ('sdk_advapi_import_library',
                                kits / 'Lib' / sdk / 'um/x64/advapi32.lib')):
                artifact(name, path)
            # Selection text is a fact, not binary banner inference.
            path = str(vs / 'VC/Auxiliary/Build/Microsoft.VCToolsVersion.default.txt')
            memory.files[path] = b'14.44.35207\n'
            old['files']['toolset_selection']['sha256'] = (
                hashlib.sha256(memory.files[path]).hexdigest())
            for path in (kits / 'Include' / sdk / 'ucrt/corecrt.h',
                         kits / 'Lib' / sdk / 'ucrt/x64/ucrt.lib',
                         vs / 'Common7/Tools/VsDevCmd.bat',
                         memory.pure(env['ProgramFiles']) / 'PowerShell/7/pwsh.exe'):
                memory.put(path)
            selection = dict(vc_root=str(base), vc_version='14.44.35207', sdk_root=str(kits),
                             sdk_version=sdk + '\\', sdk_lib_version=sdk + '\\',
                             ucrt_root=str(kits),
                             ucrt_version=sdk, host='x64', target='x64',
                             include=';'.join(map(str, (
                                 base / 'include', kits / 'Include' / sdk / 'ucrt',
                                 kits / 'Include' / sdk / 'shared',
                                 kits / 'Include' / sdk / 'um'))),
                             lib=';'.join(map(str, (
                                 base / 'lib/x64', kits / 'Lib' / sdk / 'ucrt/x64',
                                 kits / 'Lib' / sdk / 'um/x64'))),
                             cl=str(base / 'bin/Hostx64/x64/cl.exe'),
                             link=str(base / 'bin/Hostx64/x64/link.exe'))
            vswhere = str(memory.pure(env['ProgramFiles(x86)']) /
                          'Microsoft Visual Studio/Installer/vswhere.exe')
            outputs[(vswhere, '-latest', '-products', '*', '-requires',
                     'Microsoft.VisualStudio.Component.VC.Tools.x86.x64',
                     '-format', 'json', '-utf8')] = json.dumps([
                dict(installationVersion='17.14.37906.3', installationPath=str(vs))])
            outputs[(selection['cl'], '/?')] = (
                'Microsoft (R) C/C++ Optimizing Compiler Version 19.44.35230 for x64\nhelp')
            outputs[(selection['link'], '/?')] = (
                'Microsoft (R) Incremental Linker Version 14.44.35230\nhelp')

        state = dict(memory=memory, old=old, outputs=outputs, selection=selection, env=env)
        if mutation:
            mutation(state)
        legacy_bytes = json.dumps(old, sort_keys=True).encode()
        memory.put(env['R6_V1_RECEIPT'], legacy_bytes)
        memory.put(str(memory.pure(root) / 'existing-marker'))

        class Process:
            def __init__(process, argv, **kw):
                if isinstance(argv, str):
                    prefix = '"' + kw['executable'] + '" /d /v:off /s /c "'
                    self.assertTrue(argv.startswith(prefix) and argv.endswith('"'))
                    argv = [kw['executable'], '/d', '/v:off', '/s', '/c', argv[len(prefix):-1]]
                self.assertEqual(kw['shell'], False)
                self.assertEqual(kw['cwd'], root)
                self.assertEqual(kw['stdin'], subprocess.DEVNULL)
                self.assertEqual(kw['stderr'], subprocess.STDOUT)
                self.assertNotIn('CL', kw['env'])
                self.assertNotIn('LINK', kw['env'])
                calls.append((tuple(argv), kw['env']))
                if platform == 'windows' and argv[1:5] == ['/d', '/v:off', '/s', '/c']:
                    self.assertIn('call "', argv[-1])
                    self.assertIn('-arch=x64 -host_arch=x64', argv[-1])
                    self.assertIn('-vcvars_ver=14.44.35207 -winsdk=10.0.26100.0', argv[-1])
                    self.assertIn('Get-Command cl.exe', argv[-1])
                    self.assertNotIn('VSCMD_SKIP_APPLYEXT', kw['env'])
                    output = json.dumps(selection)
                else:
                    self.assertIn(tuple(argv), outputs, 'Unallowlisted metadata operation')
                    output = outputs[tuple(argv)]
                process.returncode = 0
                process.timeout = False
                if failure:
                    output, process.returncode, process.timeout = failure(tuple(argv), output)
                process.stdout = io.BytesIO(
                    output if isinstance(output, bytes) else output.encode())

            def wait(process, timeout):
                self.assertIn(timeout, (10, 2))
                if process.timeout:
                    process.timeout = False
                    raise subprocess.TimeoutExpired('synthetic', timeout)
                return process.returncode

            def poll(process):
                return process.returncode

            def kill(process):
                process.returncode = -9

        error = None
        with (mock.patch.dict(os.environ, env, clear=True),
              mock.patch('sys.platform', 'linux' if platform == 'linux' else 'win32'),
              mock.patch.object(pathlib, 'Path', memory.Path),
              mock.patch('shutil.which', side_effect=lambda name, **kw: (
                  '/usr/bin/' + name if '/' not in name else name)),
              mock.patch('subprocess.Popen', Process),
              mock.patch('subprocess.run', side_effect=AssertionError(
                  'No v1/other process calls in v2')),
              mock.patch('builtins.open', return_value=contextlib.nullcontext(io.StringIO()))):
            try:
                exec(
                    compile(SELECTED_SCRIPT, '<selected-metadata-fixture>', 'exec', optimize=2), {})
            except SystemExit as exc:
                error = str(exc)
        self.assertEqual(len(memory.writes), 1)
        receipt = json.loads(next(iter(memory.writes.values())))
        self.assertEqual(receipt['legacy_receipt_sha256'], hashlib.sha256(legacy_bytes).hexdigest()
                         if receipt['legacy_receipt_sha256'] else None)
        self.assertEqual(receipt['pin_approval'], 'NOT_GRANTED')
        self.assertEqual(receipt['native_build'], 'NOT_RUN')
        self.assertEqual(receipt['C2'], 'NOT_ADMITTED_TO_RUN')
        self.assertEqual(receipt['S3_S4'], 'BLOCKED')
        self.assertLessEqual(len(next(iter(memory.writes.values()))), 65536)
        return receipt, calls, error

    def test_valid_linux_selection_hashes_actual_resolved_files(self):
        receipt, calls, error = self.run_selected()
        self.assertIsNone(error)
        self.assertEqual(receipt['collection_status'], 'COLLECTED_UNREVIEWED')
        self.assertEqual(receipt['files']['linker']['identity'], 'bin/x86_64-linux-gnu-ld.bfd')
        self.assertEqual(
            receipt['files']['libcrypto']['identity'], 'lib/x86_64-linux-gnu/libcrypto.so.3')
        self.assertEqual(receipt['facts']['gcc_exact'], '13.3.0')
        self.assertEqual(receipt['facts']['gcc_distribution_version'], '13.3.0-6ubuntu2~24.04.1')
        self.assertEqual(receipt['facts']['linker_exact'], '2.42')
        self.assertEqual(len(receipt['files']), 9)
        self.assertEqual(len(calls), 21)

    def test_valid_windows_selected_x64_environment_and_real_banner_tokens(self):
        receipt, calls, error = self.run_selected('windows')
        self.assertIsNone(error)
        self.assertEqual(receipt['collection_status'], 'COLLECTED_UNREVIEWED')
        self.assertEqual(receipt['facts']['cl_banner_token'], '19.44.35230')
        self.assertEqual(receipt['facts']['link_banner_token'], '14.44.35230')
        self.assertEqual(receipt['facts']['selected_sdk'], '10.0.26100.0')
        self.assertEqual(
            receipt['files']['cl']['identity'], 'VC/Tools/MSVC/14.44.35207/bin/Hostx64/x64/cl.exe')
        self.assertEqual(len(receipt['files']), 12)
        self.assertEqual(len(calls), 4)
        self.assertEqual([argv[-1] for argv, _ in calls[-2:]], ['/?', '/?'])
        self.assertEqual(receipt['host_api_verification'], 'UNVERIFIED_OFFLINE')

    def test_linux_linker_version_arch_flags_and_pkgconfig_mismatches_fail_closed(self):
        mutations = [
            lambda s: s['outputs'].__setitem__(
                ('/usr/bin/x86_64-linux-gnu-gcc-13', '-print-prog-name=ld'), '/private/ld'),
            lambda s: s['outputs'].__setitem__(
                ('/usr/bin/x86_64-linux-gnu-gcc-13', '-dumpmachine'), 'aarch64-linux-gnu'),
            lambda s: s['outputs'].__setitem__(
                ('/usr/bin/x86_64-linux-gnu-ld.bfd', '--version'), 'GNU gold 2.42'),
            lambda s: s['outputs'].__setitem__(
                ('/usr/bin/pkgconf', '--cflags', 'openssl'), '-I/private/headers'),
            lambda s: s['outputs'].__setitem__(
                ('/usr/bin/pkgconf', '--libs', 'openssl'), '-lcrypto -lssl'),
            lambda s: s['outputs'].__setitem__(
                ('/usr/bin/pkgconf', '--variable=libdir', 'libssl'), '/usr/lib'),
            lambda s: s['outputs'].__setitem__(
                ('/usr/bin/pkgconf', '--modversion', 'libcrypto'), '3.0.14'),
            lambda s: s['memory'].alias(
                '/usr/lib/x86_64-linux-gnu/libcrypto.so',
                '/usr/lib/x86_64-linux-gnu/libssl.so.3'),
        ]
        for index, mutation in enumerate(mutations):
            with self.subTest(index=index):
                receipt, _, error = self.run_selected(mutation=mutation)
                self.assertEqual(receipt['collection_status'], 'INCOMPLETE')
                self.assertIsNotNone(error)

    def test_windows_wrong_compiler_sdk_arch_search_order_and_banner_deny(self):
        def shadow(s):
            path = s['memory'].put(
                'C:/Programs64/Microsoft Visual Studio/2022/Enterprise/'
                'VC/Tools/MSVC/14.44.35207/include/Windows.h')
            self.assertTrue(path.is_file())
        mutations = [shadow]
        for key, value in (('target', 'x86'), ('host', 'arm64'), ('sdk_version', '10.0.22621.0\\'),
                           ('sdk_lib_version', '10.0.22621.0\\'), ('ucrt_version', '10.0.22621.0'),
                           ('vc_version', '14.43.1'), ('cl', 'C:/private/cl.exe'),
                           ('link', 'C:/private/link.exe'), ('include', 'C:/private/headers'),
                           ('lib', ''), ('extra', 'unallowlisted')):
            mutations.append(lambda s, k=key, v=value: s['selection'].__setitem__(k, v))
        def banner(s):
            key = next(k for k in s['outputs'] if k[-1] == '/?' and k[0].endswith('cl.exe'))
            s['outputs'][key] = 'FileVersion 19.44.35230.0'
        mutations.append(banner)
        for index, mutation in enumerate(mutations):
            with self.subTest(index=index):
                receipt, _, error = self.run_selected('windows', mutation=mutation)
                self.assertEqual(receipt['collection_status'], 'INCOMPLETE')
                self.assertIsNotNone(error)

    def test_both_platforms_digest_mismatch_and_missing_selected_file_deny(self):
        for platform, name in (('linux', 'gcc'), ('windows', 'cl')):
            for operation in ('digest', 'missing'):
                def mutate(s, operation=operation, name=name, platform=platform):
                    if operation == 'digest':
                        s['old']['files'][name]['sha256'] = 'f' * 64
                    else:
                        suffix = 'gcc-13' if platform == 'linux' else 'cl.exe'
                        path = next(p for p in s['memory'].files if p.endswith(suffix))
                        del s['memory'].files[path]
                with self.subTest(platform=platform, operation=operation):
                    receipt, _, error = self.run_selected(platform, mutation=mutate)
                    self.assertEqual(receipt['collection_status'], 'INCOMPLETE')
                    self.assertIsNotNone(error)

    def test_metadata_nonzero_timeout_output_and_encoding_failures_deny(self):
        for platform in ('linux', 'windows'):
            for output, code, timeout in ((b'', 1, False), (b'', 2, False), (b'', -1, False),
                                          (b'', 0, True), (b'x' * 65537, 0, False),
                                          (b'\xff', 0, False)):
                with self.subTest(platform=platform, code=code, timeout=timeout, size=len(output)):
                    receipt, _, error = self.run_selected(
                        platform, failure=lambda argv, value, output=output, code=code,
                        timeout=timeout: (output, code, timeout))
                    self.assertEqual(receipt['collection_status'], 'INCOMPLETE')
                    self.assertIsNotNone(error)
                    self.assertTrue(all(
                        row['outcome'] == 'UNAVAILABLE' for row in receipt['commands'].values()))

    def test_legacy_binding_incomplete_or_approved_states_deny_before_commands(self):
        for key, value in (('schema', True), ('dispatch_sha', 'b' * 40), ('run_id', '124'),
                           ('runner_label', 'windows-2022'), ('pin_approval', 'GRANTED'),
                           ('collection_status', 'INCOMPLETE'), ('missing', ['gcc'])):
            receipt, calls, error = self.run_selected(
                mutation=lambda s, key=key, value=value: s['old'].__setitem__(key, value))
            self.assertEqual(receipt['collection_status'], 'INCOMPLETE')
            self.assertEqual(calls, [])
            self.assertIsNotNone(error)

    def test_windows_help_nonzero_bool_and_timeout_results_deny(self):
        for tool in ('cl.exe', 'link.exe'):
            for code, timeout in ((1, False), (2, False), (-1, False),
                                  (False, False), (True, False), (0, True)):
                def fail_help(argv, output, tool=tool, code=code, timeout=timeout):
                    if argv[0].endswith(tool) and argv[-1] == '/?':
                        return output, code, timeout
                    return output, 0, False
                with self.subTest(tool=tool, code=code, timeout=timeout):
                    receipt, _, error = self.run_selected('windows', failure=fail_help)
                    self.assertEqual(receipt['collection_status'], 'INCOMPLETE')
                    self.assertIsNotNone(error)
                    name = 'cl_help_banner' if tool == 'cl.exe' else 'link_help_banner'
                    self.assertEqual(receipt['commands'][name]['outcome'], 'UNAVAILABLE')

    def test_missing_required_windows_legacy_digests_deny(self):
        names = ('toolset_selection', 'cl', 'link', 'msvc_header', 'msvc_library',
                 'sdk_bcrypt_header', 'sdk_windows_header', 'sdk_bcrypt_import_library',
                 'sdk_advapi_import_library')
        for name in names:
            with self.subTest(name=name):
                receipt, _, error = self.run_selected(
                    'windows', mutation=lambda s, name=name: s['old']['files'].pop(name))
                self.assertEqual(receipt['collection_status'], 'INCOMPLETE')
                self.assertIsNotNone(error)

    def test_metadata_popen_keywords_are_explicit_and_preserve_pipe_contract(self):
        calls = [n for n in ast.walk(SELECTED_TREE) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
                 and n.func.value.id == 'subprocess' and n.func.attr == 'Popen']
        self.assertEqual(len(calls), 2)
        for call in calls:
            fields = {k.arg: ast.unparse(k.value) for k in call.keywords}
            self.assertNotIn(None, fields)
            expected = dict(stdin='subprocess.DEVNULL', stdout='subprocess.PIPE',
                            stderr='subprocess.STDOUT', env='env',
                            cwd="e['RUNNER_TEMP']", shell='False')
            if ast.unparse(call.args[0]) == 'command_line':
                expected['executable'] = 'argv[0]'
            self.assertEqual(fields, expected)

    def test_output_allowlist_sanitizes_paths_and_never_contains_env_or_argv(self):
        for platform in ('linux', 'windows'):
            receipt, _, _ = self.run_selected(platform)
            self.assertEqual(set(receipt), {
                'schema', 'purpose', 'status', 'pin_approval', 'native_build', 'C2',
                'host_disk_guard', 'S3_S4', 'requested_sha', 'dispatch_sha', 'run_id',
                'attempt', 'runner_label', 'legacy_receipt_sha256', 'facts', 'files',
                'commands', 'missing', 'host_api_verification',
                'vendor_file_provenance', 'collection_status'})
            output = json.dumps(receipt)
            for token in ('C:', '/usr/', '/runner', 'PATH', 'INCLUDE', 'argv', 'env',
                          'command_line'):
                self.assertNotIn(token, output)
            for row in receipt['files'].values():
                self.assertEqual(set(row), {'identity', 'sha256'})
                self.assertRegex(row['sha256'], r'^[0-9a-f]{64}$')
                self.assertNotIn('..', row['identity'].split('/'))

    def test_no_source_preprocessing_compilation_linking_or_execution_commands(self):
        for platform in ('linux', 'windows'):
            _, calls, _ = self.run_selected(platform)
            for argv, _ in calls:
                joined = ' '.join(argv)
                for token in ('/Bv', '/Zs', '/TC', '/OUT:', '-o ', '-E ', '-c ', '.c"',
                              '.obj', '.o '):
                    self.assertNotIn(token, joined)
                if argv[0].endswith(('cl.exe', 'link.exe')):
                    self.assertEqual(argv[1:], ('/?',))
        self.assertNotIn('FileVersion', ast.unparse(next(
            n for n in SELECTED_TREE.body
            if isinstance(n, ast.FunctionDef) and n.name == 'banners')).split('#')[0])

    def test_v1_emitter_bytes_pins_matrix_trigger_and_allowlist_preserved(self):
        legacy = WORKFLOW.read_bytes().split(b'      # Additive v2 sidecar:', 1)[0]
        # Compare canonical Git blob bytes on both LF and CRLF checkouts.
        legacy = legacy.replace(b'\r\n', b'\n')
        self.assertEqual(hashlib.sha256(legacy[:-1]).hexdigest(),
                         'f69a6417c09ab40ef3c1b14496c448cc5a94cc76be2811c9ee28e30625e5091f')
        self.assertEqual(TEXT.count('timeout-minutes: 5'), 1)
        self.assertEqual(TEXT.count('shell: python'), 2)
        self.assertNotIn('actions/checkout', TEXT)
        self.assertNotIn('shell=True', ast.unparse(SELECTED_TREE))
        self.assertEqual(TEXT.count('          retention-days: 7'), 2)
        self.assertIn('path: ${{ steps.selected.outputs.receipt }}', TEXT)
        self.assertFalse(any(isinstance(n, ast.Assert) for n in ast.walk(SELECTED_TREE)))

if __name__ == '__main__':
    unittest.main()
