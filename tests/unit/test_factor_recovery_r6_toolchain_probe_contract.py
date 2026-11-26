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
    exec(compile(ast.Module(body=[node], type_ignores=[]), '<inventory-function>', 'exec'), namespace)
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
    exec(compile(ast.Module(body=TREE.body[start:end], type_ignores=[]), '<dispatch-gate>', 'exec'), namespace)


def collection_status(receipt):
    node = next(n for n in TREE.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name)
                        and t.value.id == 'r' and isinstance(t.slice, ast.Constant)
                        and t.slice.value == 'collection_status' for t in n.targets))
    exec(compile(ast.Module(body=[node], type_ignores=[]), '<receipt-status>', 'exec'), {'r': receipt})
    return receipt['collection_status']


class ToolchainProbeContract(unittest.TestCase):
    def test_inline_python_parses(self):
        self.assertTrue(TREE.body)
        self.assertEqual(TEXT.count('        run: |'), 1)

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
                         subprocess=types.SimpleNamespace(run=fake_run, TimeoutExpired=TimeoutError))
        function('valid_debian_version', namespace)
        function('scalar', namespace)
        function('query', namespace)
        loop = next(n for n in ast.walk(TREE) if isinstance(n, ast.For)
                    and isinstance(n.target, ast.Name) and n.target.id == 'package')
        exec(compile(ast.Module(body=[loop], type_ignores=[]), '<package-fixture>', 'exec'), namespace)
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
                self.assertEqual(receipt['observations']['package_libssl3t64']['value'], 'UNAVAILABLE')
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
        self.assertIn('platform.machine()', receipt['observations']['runner_architecture']['provenance'])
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
                    self.assertEqual(receipt['observations']['runner_architecture']['value'], 'UNAVAILABLE')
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
                   for key, value in zip(n.keys, n.values)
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
                env['R6_INPUTS'] = json.dumps(dict(target_sha='a' * 40, confirm_metadata_only=value))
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
        self.assertEqual(actions, ['actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'])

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
                      "['ld', '--version']", 'dpkg-query', '--modversion', '-providers', 'FileVersionInfo'):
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
                    'commands', 'observations', 'files', 'missing', 'independent_official_image_comparison'):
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
                       types.SimpleNamespace(returncode=0, stdout=b'x' * 16385, stderr=b''), Timeout()):
            def fake_run(*args, **kwargs):
                self.assertEqual(kwargs['timeout'], 10)
                if isinstance(result, Exception):
                    raise result
                return result
            namespace = dict(r=dict(commands={}, missing=[]), e={}, os=types.SimpleNamespace(devnull='null'),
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
        self.assertLess(SCRIPT.index("require(e['GITHUB_REPOSITORY']"), SCRIPT.index('subprocess.run'))
        self.assertLess(SCRIPT.index("require(values['confirm_metadata_only'] is True)"), SCRIPT.index('base.mkdir()'))


if __name__ == '__main__':
    unittest.main()
