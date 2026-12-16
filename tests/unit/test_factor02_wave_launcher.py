"""Offline real launcher/control-boundary tests; never Docker, PG or a live lease."""

import ast
import copy
import hashlib
import json
import subprocess
import tempfile
import time
import types
import unittest
from contextlib import nullcontext
from contextvars import ContextVar
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call, patch
from uuid import UUID

from scripts import business_recalc_measure as driver
from scripts import factor02_measurement as measurement
from scripts import factor02_runtime_contract as runtime
from scripts import factor02_supervisor as supervisor
from scripts import factor02_wave_launcher as launcher
from tests.unit import test_factor02_runtime_contract as fixtures

REAL_SCOPE_PATHS = launcher.scope_paths
SAFETY_AST_BASELINE = "ae162902d000099a2ff34a02099462f31fd13825"
# Exact module set declared in the original SOURCE_AND_TEST_PROTECTION record.
PROTECTED_SAFETY_MODULES = (
    "scripts/factor02_measurement.py",
    "scripts/factor02_supervisor.py",
    "scripts/business_recalc_measure.py",
    "scripts/factor02_runtime_contract.py",
    "scripts/business_sql_snapshot.py",
    "scripts/v14_test_database.py",
    "scripts/factor02_wave_launcher.py",
    "scripts/factor02_cpd_admission.py",
)


def safety_functions(tree):
    return [ast.dump(n, include_attributes=False) for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]


def qualified_safety_functions(tree, prefix=""):
    found = {}
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = prefix+node.name
            if not isinstance(node, ast.ClassDef):
                found[name] = node
            found.update(qualified_safety_functions(node, name+"."))
        else:
            found.update(qualified_safety_functions(node, prefix))
    return found


class SafetyAstContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract.json")
                                  .read_text(encoding="utf-8"))
        cls.historical = {name: ast.parse(subprocess.check_output(
            ["git", "show", SAFETY_AST_BASELINE+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.current = {name: ast.parse(Path(name).read_text(encoding="utf-8"))
                       for name in PROTECTED_SAFETY_MODULES}
        cls.continuation = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v2.json")
                                      .read_text(encoding="utf-8"))
        cls.latest = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v3.json")
                               .read_text(encoding="utf-8"))
        cls.previous_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.latest["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        execution_path = Path("docs/acceptance/factor02_safety_ast_contract_v16.json")
        cls.execution_contract = json.loads(execution_path.read_text(encoding="utf-8"))
        cls.v15_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v15.json")
                                      .read_text(encoding="utf-8"))
        cls.v14_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v14.json")
                                      .read_text(encoding="utf-8"))
        cls.v13_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v13.json")
                                      .read_text(encoding="utf-8"))
        cls.v12_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v12.json")
                                      .read_text(encoding="utf-8"))
        cls.v11_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v11.json")
                                      .read_text(encoding="utf-8"))
        cls.v10_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v10.json")
                                      .read_text(encoding="utf-8"))
        cls.v9_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v9.json")
                                     .read_text(encoding="utf-8"))
        cls.v8_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v8.json")
                                     .read_text(encoding="utf-8"))
        cls.v7_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v7.json")
                                     .read_text(encoding="utf-8"))
        cls.v6_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v6.json")
                                     .read_text(encoding="utf-8"))
        cls.v5_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v5.json")
                                    .read_text(encoding="utf-8"))
        cls.v4_contract = json.loads(Path("docs/acceptance/factor02_safety_ast_contract_v4.json")
                                    .read_text(encoding="utf-8"))
        cls.v15_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.execution_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v14_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v15_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v13_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v14_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v12_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v13_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v11_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v12_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v10_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v11_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v9_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v10_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v8_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v9_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v7_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v8_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v6_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v7_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v5_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v6_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v4_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v5_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}
        cls.v3_current = {name: ast.parse(subprocess.check_output(
            ["git", "show", cls.v4_contract["baseline_commit"]+":"+name], timeout=5))
            for name in PROTECTED_SAFETY_MODULES}


    def assert_module(self, name, tree):
        fixed = self.execution_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(tree, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(tree).items()},
            fixed["functions"], name)
        v15_prev = self.v15_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v15_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v15_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v15_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v15_prev).items()},
            fixed["functions"], name)
        v14_prev = self.v14_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v14_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v14_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v14_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v14_prev).items()},
            fixed["functions"], name)
        v13_prev = self.v13_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v13_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v13_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v13_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v13_prev).items()},
            fixed["functions"], name)
        v12_prev = self.v12_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v12_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v12_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v12_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v12_prev).items()},
            fixed["functions"], name)
        v11_prev = self.v11_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v11_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v11_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v11_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v11_prev).items()},
            fixed["functions"], name)
        v10_prev = self.v10_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v10_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v10_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v10_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v10_prev).items()},
            fixed["functions"], name)
        v9_prev = self.v9_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v9_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v9_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v9_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v9_prev).items()},
            fixed["functions"], name)
        v8_prev = self.v8_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v8_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v8_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v8_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v8_prev).items()},
            fixed["functions"], name)
        v7_prev = self.v7_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v7_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v7_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v7_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v7_prev).items()},
            fixed["functions"], name)
        v6_prev = self.v6_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v6_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v6_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v6_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v6_prev).items()},
            fixed["functions"], name)
        v5_prev = self.v5_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(v5_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v5_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(v5_prev, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(v5_prev).items()},
            fixed["functions"], name)
        previous = self.v4_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(previous, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        fixed = self.v4_contract["modules"][name]
        self.assertEqual(hashlib.sha256(ast.dump(previous, include_attributes=False).encode())
                         .hexdigest(), fixed["current_ast_sha256"], name)
        self.assertEqual({key: hashlib.sha256(ast.dump(node, include_attributes=False)
            .encode()).hexdigest() for key,node in qualified_safety_functions(previous).items()},
            fixed["functions"], name)
        # Current v8 and fixed historical v7/v6/v5/v4/v3/v2/v1 all remain checked.
        tree = self.v3_current[name]
        self.assertEqual(hashlib.sha256(ast.dump(tree, include_attributes=False).encode())
                         .hexdigest(), fixed["previous_ast_sha256"], name)
        prior = self.previous_current[name]
        old_nodes = qualified_safety_functions(prior)
        nodes = qualified_safety_functions(tree)
        allowed = self.latest["authorized_function_changes"].get(name, {})
        self.assertEqual(set(nodes), set(old_nodes) | {
            key for key, value in allowed.items() if value["kind"] == "NEW"}, name)
        for key, node in nodes.items():
            digest = hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()
            if key in allowed:
                self.assertEqual(digest, allowed[key]["current_ast_sha256"], (name, key))
                if key in old_nodes:
                    self.assertEqual(hashlib.sha256(ast.dump(old_nodes[key],
                        include_attributes=False).encode()).hexdigest(),
                        allowed[key]["previous_ast_sha256"], (name, key))
            else:
                self.assertEqual(ast.dump(node, include_attributes=False),
                                 ast.dump(old_nodes[key], include_attributes=False), (name, key))

        def restore(node, prefix=""):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                key = prefix+node.name
                if key in allowed:
                    return copy.deepcopy(old_nodes[key]) if key in old_nodes else None
                prefix = key+"."
            for field, value in ast.iter_fields(node):
                if isinstance(value, list):
                    result = []
                    for item in value:
                        if isinstance(item, ast.AST):
                            restored = restore(item, prefix)
                            if restored is not None:
                                result.append(restored)
                        else:
                            result.append(item)  # Preserve significant kw_defaults None.
                    setattr(node, field, result)
                elif isinstance(value, ast.AST):
                    setattr(node, field, restore(value, prefix))
            return node
        assignments = self.latest["allowed_module_assignments"].get(name, [])
        def statements(value, changed=False):
            value = copy.deepcopy(value)
            if changed:
                value = restore(value)
            bindings = {n.targets[0].id: n for n in value.body
                        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                        and n.targets[0].id in assignments}
            declared = self.latest["module_assignment_ast_sha256"].get(name, {})
            self.assertEqual(set(declared), set(assignments))
            for key, hashes in declared.items():
                expected = hashes["current_ast_sha256" if changed else "previous_ast_sha256"]
                actual = (hashlib.sha256(ast.dump(bindings[key], include_attributes=False)
                                        .encode()).hexdigest() if key in bindings else None)
                self.assertEqual(actual, expected, (name, key))
            approved = self.latest["authorized_module_statements"].get(name, {})
            if approved:
                entry = next(n for n in value.body if isinstance(n, ast.If))
                expected = approved["__main__"][
                    "current_ast_sha256" if changed else "previous_ast_sha256"]
                self.assertEqual(hashlib.sha256(ast.dump(entry, include_attributes=False)
                                 .encode()).hexdigest(), expected)
                original = next(n for n in prior.body if isinstance(n, ast.If))
                value.body[value.body.index(entry)] = copy.deepcopy(original)
            value.body = [n for n in value.body if not (
                isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id in assignments)]
            return ast.dump(value, include_attributes=False)
        self.assertEqual(statements(prior), statements(tree, True), name)
        # Only after the current layer passed, validate unchanged v2 against its
        # exact historical current source, not a regenerated historical hash.
        tree = prior
        old = self.historical[name]
        previous = qualified_safety_functions(old)
        current = qualified_safety_functions(tree)
        authorized = self.continuation["authorized_function_changes"].get(name, {})
        self.assertEqual(set(current), set(previous) | {
            key for key, value in authorized.items() if value["kind"] == "NEW"}, name)
        for key, node in current.items():
            if key in authorized:
                self.assertEqual(hashlib.sha256(ast.dump(node, include_attributes=False)
                    .encode()).hexdigest(), authorized[key]["current_ast_sha256"], (name, key))
                if key in previous:
                    self.assertEqual(hashlib.sha256(ast.dump(previous[key],
                        include_attributes=False).encode()).hexdigest(),
                        authorized[key]["previous_ast_sha256"], (name, key))
            else:
                self.assertEqual(ast.dump(node, include_attributes=False),
                                 ast.dump(previous[key], include_attributes=False), (name, key))

        def normalize(node, prefix=""):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                key = prefix+node.name
                if key in authorized:
                    return copy.deepcopy(previous[key]) if key in previous else None
                prefix = key+"."
            for field, value in ast.iter_fields(node):
                if isinstance(value, list):
                    items = []
                    for item in value:
                        if isinstance(item, ast.AST):
                            changed = normalize(item, prefix)
                            if changed is not None:
                                items.append(changed)
                        else:
                            items.append(item)  # None is significant in kw_defaults.
                    setattr(node, field, items)
                elif isinstance(value, ast.AST):
                    setattr(node, field, normalize(value, prefix))
            return node

        allowed = self.contract["allowed_module_assignments"].get(name, []) + \
            self.continuation["additional_allowed_module_assignments"].get(name, [])
        def fixed_statements(value, *, changed=False):
            value = copy.deepcopy(value)
            if changed:
                value = normalize(value)
            value.body = [n for n in value.body if not (
                isinstance(n, ast.Assign) and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name) and n.targets[0].id in allowed)]
            return ast.dump(value, include_attributes=False)
        self.assertEqual(fixed_statements(old), fixed_statements(tree, changed=True), name)

    def assert_modules(self, trees):
        self.assertEqual(set(trees), set(self.contract["modules"]))
        for name, tree in trees.items():
            self.assert_module(name, tree)

    def assert_historical_contract(self):
        commit = "88716b013fd17f3cfd25524bbb11da1d24e67d6a"
        path = "docs/acceptance/factor02_safety_ast_contract.json"
        self.assertEqual(self.continuation["previous_reviewed_commit"], commit)
        historical = subprocess.check_output(["git", "show", commit+":"+path], timeout=5)
        self.assertEqual(hashlib.sha256(historical).hexdigest(),
                         self.continuation["historical_contract_sha256"])
        current = subprocess.check_output(["git", "show", "HEAD:"+path], timeout=5)
        self.assertEqual(current, historical)
        # Only CRLF -> LF is equivalent; all other bytes remain significant.
        self.assertEqual(Path(path).read_bytes().replace(b"\r\n", b"\n"), historical)

    def assert_binding_with_bytes(self, worktree, *, historical=None, head=None):
        path = "docs/acceptance/factor02_safety_ast_contract.json"
        commit = "88716b013fd17f3cfd25524bbb11da1d24e67d6a"
        original = subprocess.check_output(["git", "show", commit+":"+path], timeout=5)
        with patch.object(subprocess, "check_output", side_effect=[
                original if historical is None else historical,
                original if head is None else head]) as git, \
                patch.object(Path, "read_bytes", return_value=worktree):
            self.assert_historical_contract()
        self.assertEqual(git.call_args_list, [
            call(["git", "show", commit+":"+path], timeout=5),
            call(["git", "show", "HEAD:"+path], timeout=5)])

    def historical_contract_bytes(self):
        return subprocess.check_output(["git", "show",
            "88716b013fd17f3cfd25524bbb11da1d24e67d6a:"
            "docs/acceptance/factor02_safety_ast_contract.json"], timeout=5)

    def test_historical_contract_accepts_linux_lf(self):
        self.assert_binding_with_bytes(self.historical_contract_bytes())

    def test_historical_contract_accepts_windows_crlf(self):
        self.assert_binding_with_bytes(self.historical_contract_bytes().replace(b"\n", b"\r\n"))

    def test_historical_contract_rejects_wrong_historical_blob(self):
        original = self.historical_contract_bytes()
        with self.assertRaises(AssertionError):
            self.assert_binding_with_bytes(original, historical=original+b" ")

    def test_historical_contract_rejects_missing_git_object(self):
        with patch.object(subprocess, "check_output", side_effect=
                subprocess.CalledProcessError(128, ["git", "show"])), \
                self.assertRaises(subprocess.CalledProcessError):
            self.assert_historical_contract()

    def test_historical_contract_rejects_changed_head(self):
        original = self.historical_contract_bytes()
        with self.assertRaises(AssertionError):
            self.assert_binding_with_bytes(original, head=original+b" ")

    def test_historical_contract_rejects_worktree_content_change(self):
        original = self.historical_contract_bytes()
        changed = original.replace(b"false", b"true", 1)
        self.assertNotEqual(original, changed)
        with self.assertRaises(AssertionError):
            self.assert_binding_with_bytes(changed)

    def test_historical_contract_rejects_other_byte_changes(self):
        original = self.historical_contract_bytes()
        for changed in (original+b" ", original.replace(b" ", b"", 1), original[:-1],
                        b"\xef\xbb\xbf"+original,
                        original.replace(b"\n", b"\r", 1), original+b"\0"):
            with self.subTest(digest=hashlib.sha256(changed).hexdigest()), \
                    self.assertRaises(AssertionError):
                self.assert_binding_with_bytes(changed)

    def test_historical_contract_rejects_nonzero_git(self):
        original = self.historical_contract_bytes()
        with patch.object(subprocess, "check_output", side_effect=[original,
                subprocess.CalledProcessError(1, ["git", "show"])]), \
                self.assertRaises(subprocess.CalledProcessError):
            self.assert_historical_contract()

    def test_historical_contract_rejects_git_timeout(self):
        with patch.object(subprocess, "check_output", side_effect=
                subprocess.TimeoutExpired(["git", "show"], 5)), \
                self.assertRaises(subprocess.TimeoutExpired):
            self.assert_historical_contract()

    def test_historical_contract_rejects_replaced_expected_hash(self):
        original = self.historical_contract_bytes()
        for wrong in ("0"*64,
                "b5fcfd7618a9c0a7326f48e222b02faa6c43e21d5ebb67d33f555f4d0f79576d"):
            with self.subTest(expected_hash=wrong), \
                    patch.dict(self.continuation, historical_contract_sha256=wrong), \
                    self.assertRaises(AssertionError):
                self.assert_binding_with_bytes(original)

    def test_declared_and_tested_protection_modules_are_identical(self):
        self.assertEqual(set(self.contract["modules"]), set(PROTECTED_SAFETY_MODULES))
        self.assertEqual(self.contract["baseline_commit"], SAFETY_AST_BASELINE)
        self.assertEqual(len(PROTECTED_SAFETY_MODULES), 8)
        self.assertEqual(set(self.continuation["protected_modules"]), set(PROTECTED_SAFETY_MODULES))
        self.assert_historical_contract()
        self.assertIs(self.continuation["execution_authorized"], False)
        self.assertEqual(self.continuation["current_function_nodes"], 187)
        self.assertEqual({module: set(functions) for module, functions in
            self.continuation["authorized_function_changes"].items()}, {
                "scripts/factor02_runtime_contract.py": {"verify_checkout", "verify_checkout.git"},
                "scripts/factor02_measurement.py": {
                    "record_executor_failure", "executor_failure_details"},
                "scripts/factor02_cpd_admission.py": {"repository_facts", "repository_facts.git"}})
        self.assertEqual(self.continuation["additional_allowed_module_assignments"], {
            "scripts/factor02_cpd_admission.py": ["HISTORICAL_V10_PINNED_SOURCES"]})
        self.assertIs(self.contract["execution_authorized"], False)
        self.assertEqual(self.contract["allowed_module_assignments"], {
            "scripts/factor02_runtime_contract.py": ["APPROVED_POLICY_SHA256"],
            "scripts/factor02_wave_launcher.py": ["APPROVED_WAVE_ID", "APPROVED_SCOPE_PATH",
                                                 "REPO_ROOT", "APPROVAL_ROOT"],
            "scripts/factor02_cpd_admission.py": ["SOURCE_CONTRACT_VERSION",
                "HISTORICAL_V8_PINNED_SOURCES", "HISTORICAL_V9_PINNED_SOURCES", "PINNED_SOURCES"],
        })

    def test_all_protected_function_baselines_match_historical_git(self):
        for name, tree in self.historical.items():
            nodes = safety_functions(tree)
            expected = self.contract["modules"][name]
            with self.subTest(module=name):
                self.assertEqual(len(nodes), expected["function_nodes"])
                self.assertEqual(hashlib.sha256(json.dumps(nodes, separators=(",", ":"))
                    .encode()).hexdigest(), expected["function_ast_sha256"])
        self.assertEqual(sum(v["function_nodes"] for v in self.contract["modules"].values()), 186)
        self.assert_modules(self.current)

    def test_every_protected_function_mutation_is_rejected(self):
        checked = 0
        for name, tree in self.current.items():
            count = len(safety_functions(tree))
            for index in range(count):
                changed = copy.deepcopy(tree)
                functions = [n for n in ast.walk(changed)
                             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
                functions[index].body.insert(0, ast.Raise(exc=ast.Call(
                    func=ast.Name(id="RuntimeError", ctx=ast.Load()),
                    args=[ast.Constant(value="OFFLINE_UNAUTHORIZED_MUTATION")], keywords=[])))
                with self.subTest(module=name, function_index=index), \
                     self.assertRaises(AssertionError):
                    self.assert_module(name, changed)
                checked += 1
        self.assertEqual(checked, sum(len(self.execution_contract["modules"][name]["functions"])
                                     for name in PROTECTED_SAFETY_MODULES))

    def test_missing_or_extra_module_is_rejected(self):
        for name in PROTECTED_SAFETY_MODULES:
            incomplete = dict(self.current)
            incomplete.pop(name)
            with self.subTest(missing=name), self.assertRaises(AssertionError):
                self.assert_modules(incomplete)
        with self.assertRaises(AssertionError):
            self.assert_modules(dict(self.current, unapproved=ast.parse("")))

    def test_allowed_binding_names_do_not_permit_unreviewed_values(self):
        for name, assignments in self.latest["allowed_module_assignments"].items():
            for key in assignments:
                changed = copy.deepcopy(self.current[name])
                binding = next(n for n in changed.body if isinstance(n, ast.Assign)
                               and isinstance(n.targets[0], ast.Name) and n.targets[0].id == key)
                binding.value = ast.Constant(value=True if isinstance(binding.value, ast.Constant)
                                             and binding.value.value is None else None)
                with self.subTest(module=name, binding=key), self.assertRaises(AssertionError):
                    self.assert_module(name, changed)

    def test_unapproved_module_level_assignment_is_rejected(self):
        for name, tree in self.current.items():
            changed = copy.deepcopy(tree)
            changed.body.append(ast.parse("UNAPPROVED_AUTHORITY = True").body[0])
            with self.subTest(module=name), self.assertRaises(AssertionError):
                self.assert_module(name, changed)


class ApprovalPathTests(unittest.TestCase):
    def test_scope_path_is_derived_from_repository_not_current_directory(self):
        root = Path(launcher.__file__).absolute().parents[1]
        self.assertEqual(launcher.APPROVAL_ROOT,
                         root.parent/(root.name+".codex_tmp")/"factor02_approvals")
        self.assertIsNone(launcher.APPROVED_SCOPE_PATH)

    def test_scope_path_moves_with_each_checkout_without_io(self):
        tree = ast.parse(Path(launcher.__file__).read_text(encoding="utf-8"))
        names = {"REPO_ROOT", "APPROVAL_ROOT", "APPROVED_SCOPE_PATH"}
        assignments = [n for n in tree.body if isinstance(n, ast.Assign)
                       and isinstance(n.targets[0], ast.Name) and n.targets[0].id in names]
        self.assertEqual({n.targets[0].id for n in assignments}, names)
        with tempfile.TemporaryDirectory() as directory:
            locations = []
            for name in ("checkout alpha", "独立项目"):
                root = Path(directory)/name
                namespace = dict(Path=Path, __file__=str(
                    root/"scripts"/"factor02_wave_launcher.py"),
                                 APPROVED_WAVE_ID=launcher.APPROVED_WAVE_ID)
                executable = ast.Module(body=assignments, type_ignores=[])
                exec(compile(executable, "offline-path-bindings", "exec"), namespace)
                expected = root.parent/(root.name+".codex_tmp")/"factor02_approvals"
                self.assertEqual(namespace["APPROVAL_ROOT"], expected)
                self.assertIsNone(namespace["APPROVED_SCOPE_PATH"])
                self.assertFalse(expected.exists())
                locations.append(expected)
            self.assertNotEqual(*locations)

    def test_path_binding_has_no_environment_or_cli_override(self):
        tree = ast.parse(Path(launcher.__file__).read_text(encoding="utf-8"))
        assignments = [n for n in tree.body if isinstance(n, ast.Assign)
                       and isinstance(n.targets[0], ast.Name)
                       and n.targets[0].id in {"REPO_ROOT", "APPROVAL_ROOT", "APPROVED_SCOPE_PATH"}]
        calls = {ast.unparse(n.func) for assignment in assignments
                 for n in ast.walk(assignment) if isinstance(n, ast.Call)}
        self.assertEqual(calls, {"Path", "Path(__file__).absolute"})


def offline_scope(record):
    scope = copy.deepcopy(record)
    scope.pop("scope_sha256", None)
    record["scope_sha256"] = runtime.digest(scope)
    return scope


def sample():
    return dict(sampled=time.monotonic(), host_free=50*measurement.GIB,
        host_ram_free=12*measurement.GIB, docker_ram=10*measurement.GIB, docker_cpus=4,
        logical=10*measurement.GIB, allocated=5*measurement.GIB,
        identity=dict(volume="vhdx", device=1, inode=2, evidence_volume="primary",
                      fallback_volume="independent"),
        physical_disks=["4"*64, "4"*64, "5"*64], app_bytes=measurement.GIB,
        app_rss=measurement.GIB, pg_bytes=measurement.GIB, app_oom=False, pg_oom=False,
        pg_fs_free=20*measurement.GIB, evidence_free=20*measurement.GIB,
        fallback_free=2*measurement.GIB, runner_alive=True, supervisor_alive=True,
        db_bytes=100, evidence_bytes=100, output_writable=True,
        app_memory_peak=measurement.GIB, pg_memory_peak=measurement.GIB,
        app_cpu_usec=100, pg_cpu_usec=100)


class OfflineHost(launcher.Host):
    """Fault injection only at host operation boundaries. Real monitor and guard."""
    def __init__(self, record, fail=None):
        super().__init__(record)
        self.fail, self.events, self.configs = fail, [], []

    def event(self, name):
        self.events.append(name)
        if self.fail == name:
            raise ValueError("OFFLINE_INJECTED_FAILURE")

    def identity(self):
        self.event("identity")

    def prepare(self):
        self.event("prepare")
        for key in ("evidence", "fallback", "private"):
            self.create_directory(key)
        return str(Path(self.record["private"])/"secrets")

    def storage_disks(self):
        return self.record["physical_disks"]

    def preflight(self):
        self.event("preflight")
        value = sample()
        if self.fail == "memory":
            value["host_ram_free"] = measurement.GIB
        if self.fail == "fallback":
            value["identity"]["fallback_volume"] = "vhdx"
        return value

    def volume(self, config):
        self.event("volume")

    def create(self, config, role):
        self.event("create-"+role)
        identity = "3"*64 if role == "PG" else f'{config["arm_index"]+16:064x}'
        if self.fail == "app-unknown" and role == "APP":
            raise ValueError("F02_CREATE_UNCONFIRMED")
        return identity

    def start(self, config, role):
        self.event("start-"+role)
        if role == "APP":
            assert (Path(config["identity_host_dir"])/"identity.json").is_file()
            self.configs.append(copy.deepcopy(config))

    def ready(self, config):
        self.event("ready")
        return "123456789"

    def bind(self, config):
        self.event("bind")
        super().bind(config)

    def inspect(self, config, role):
        fixture = fixtures.RuntimeContractTests()
        fixture.config = config
        app, pg = fixture.actual()
        app["State"] = dict(Status="created", Running=False)
        if self.fail == "app-id":
            app["Id"] = "0"*64
        if self.fail == "mount":
            app["Mounts"][0]["RW"] = True
        if self.fail == "image":
            app["Image"] = "sha256:"+"0"*64
        return app if role == "APP" else pg

    def monitor(self, config):
        self.event("monitor")
        expected = runtime.identity_from_config(config)
        def collect():
            self.event("collect")
            return sample()
        def cleanup(*args):
            self.event("cleanup")
            assert args[0] == config["arm_deadline_monotonic"]
            assert args[1].arm_started == config["arm_started_monotonic"]
            if self.fail in ("publication", "exit", "ownership"):
                raise ValueError("OFFLINE_UNSAFE_CLEANUP")
            value = json.loads((Path(self.record["evidence"])/config["lease_name"])
                               .read_text(encoding="utf-8"))
            assert value["state"] == "REVOKED"
            return "CONFIRMED_OWNED_DATABASE_ABSENT"
        observer = SimpleNamespace(collect=collect, execution_expected=expected,
            finished=lambda: True, cleanup=cleanup, observer_sql_calls=0,
            cancel=lambda *a: None, stop=lambda *a: None)
        def observe(guard, collect, emit, *a, **k):
            assert isinstance(guard, measurement.ResourceGuard)
            self.event("admitted")
            path = Path(self.record["evidence"])/config["lease_name"]
            if self.fail in ("lease-missing", "lease-expired", "lease-identity"):
                if self.fail == "lease-missing":
                    path.unlink()
                else:
                    value = json.loads(path.read_text(encoding="utf-8"))
                    value["observed_epoch" if self.fail == "lease-expired" else "run_id"] = (
                        time.time()-11 if self.fail == "lease-expired" else fixtures.WAVE)
                    path.write_text(json.dumps(value), encoding="utf-8")
            measurement.verify_lease(path, config["run_id"], expected=expected)
            self.event("app-db")
            if self.fail == "business":
                return dict(status="FAILED", cleanup="RETAINED")
            return dict(status="EXIT_REQUIRES_VERIFICATION", cleanup="NOT_ATTEMPTED")
        with patch.object(supervisor, "LiveObservation", return_value=observer), \
             patch.object(supervisor, "verify_wave_inventory"), \
             patch.object(supervisor, "observe_loop", side_effect=observe):
            return super().monitor(config)

    def result(self, config):
        self.event("result")
        if self.fail == "evidence":
            raise OSError("OFFLINE_OUTPUT_FAILURE")
        return dict(run_id=config["run_id"], factor02=dict(status="COMPLETE", commit="CONFIRMED"),
            runs=[dict(job_status="SUCCESS", publication_state="PUBLISHED")],
            dataset_sha256="d"*64, raw_snapshot={"scale":config["scale"]},
            raw_daily_rows={"Smoke":6650, "Small":33250, "Medium":105900}[config["scale"]],
            windows={"scale":config["scale"]}, tables={"factor":"a"*64},
            root_row_counts={"factor":1})

    def stop(self, config, roles):
        self.event("stop")

    def persist(self, name, value):
        if self.fail == "evidence":
            raise OSError("OFFLINE_OUTPUT_FAILURE")
        return super().persist(name, value)


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        p = Path(self.directory.name)
        self.record = dict(schema="factor02.wave-authorization.v1", wave_id=fixtures.WAVE,
            owner_approved=True, scope="FACTOR02_SYNTHETIC_BASELINE_9",
            business_sha=runtime.BUSINESS_SHA, harness_sha="1"*40,
            policy_sha256=runtime.policy_identity(), budget_seconds=28800,
            resources=dict(pg=1, volumes=1, serial_apps=9, concurrent_containers=2,
                           new_networks=0, new_images=0), expires_epoch=time.time()+28799,
            vhdx_identity=dict(volume="vhdx", device=1, inode=2),
            physical_disks=["4"*64, "4"*64, "5"*64],
            evidence=str(p/"primary"/fixtures.WAVE), fallback=str(p/"fallback"/fixtures.WAVE),
            private=str(p/"private"), source=str(p/"source"), vhdx=str(p/"disk.vhdx"))
        (p/"primary").mkdir()
        (p/"fallback").mkdir()
        self.approve = patch.object(runtime, "APPROVED_POLICY_SHA256", runtime.policy_identity())
        self.approve.start()
        self.addCleanup(self.approve.stop)
        self.grant = patch.object(launcher, "APPROVED_WAVE_ID", fixtures.WAVE)
        self.grant.start()
        self.addCleanup(self.grant.stop)
        # Independently prepared fixture approval; mutations change only the candidate.
        self.scope = offline_scope(self.record)
        self.scope_grant = patch.object(launcher, "approved_scope", return_value=self.scope)
        self.scope_grant.start()
        self.addCleanup(self.scope_grant.stop)
        self.layout = patch.object(launcher, "scope_paths", side_effect=lambda r:
            {k: runtime.mount_source(r[k]) for k in
             ("evidence", "fallback", "private", "source", "vhdx")})
        self.layout.start()
        self.addCleanup(self.layout.stop)

    def test_nine_real_launcher_arms_use_real_initial_monitor_guard_and_unique_leases(self):
        host = OfflineHost(self.record)
        result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(host.events.count("volume"), 1)
        self.assertEqual(host.events.count("create-PG"), 1)
        self.assertEqual(host.events.count("create-APP"), 9)
        self.assertEqual([c["scale"] for c in host.configs], list(launcher.SCALES))
        self.assertEqual(len({c["run_id"] for c in host.configs}), 9)
        self.assertEqual(len({c["app_id"] for c in host.configs}), 9)
        for i, config in enumerate(host.configs, 1):
            self.assertEqual(config["lease_name"], f"lease-{i}.json")
            value = json.loads((Path(self.record["evidence"])/config["lease_name"])
                              .read_text(encoding="utf-8"))
            self.assertEqual(value["state"], "REVOKED")
            self.assertEqual(value["run_id"], config["run_id"])
        # Every arm's real first collect precedes admitted proof and simulated DB.
        events = [v for v in host.events if v in ("create-APP", "bind", "start-APP", "collect",
                                                  "admitted", "app-db", "cleanup", "result")]
        self.assertEqual(events, ["create-APP", "bind", "start-APP", "collect", "admitted",
                                  "app-db", "cleanup", "result"]*9)
        wave = json.loads((Path(self.record["evidence"])/"wave.json").read_text(encoding="utf-8"))
        self.assertGreater(wave["started_epoch"], time.time()-30)

    def test_no_authority_or_policy_can_reach_any_mutation(self):
        for key in ("wave", "policy"):
            host = OfflineHost(self.record)
            with self.subTest(key=key), patch.object(
                launcher if key == "wave" else runtime,
                "APPROVED_WAVE_ID" if key == "wave" else "APPROVED_POLICY_SHA256", None):
                with self.assertRaises(ValueError):
                    launcher.Launcher(self.record, host).run()
                self.assertEqual(host.events, [])

    def test_changed_authorization_scope_deadline_and_identity_are_rejected(self):
        for key, value in (("harness_sha", "invalid"), ("policy_sha256", "0"*64),
            ("business_sha", "0"*40), ("scope", "production"), ("budget_seconds", 28801),
            ("expires_epoch", time.time()-1), ("owner_approved", False), ("wave_id", fixtures.RUN)):
            host = OfflineHost(self.record)
            with self.subTest(key=key), self.assertRaises(ValueError):
                launcher.Launcher(dict(self.record, **{key:value}), host).run()
            self.assertEqual(host.events, [])

    def test_every_host_failure_stops_without_a_replacement_arm(self):
        cases = ("preflight", "fallback", "memory", "volume", "create-PG", "start-PG",
            "ready", "app-unknown", "app-id", "mount", "image", "bind", "start-APP",
            "monitor", "collect", "lease-missing", "lease-expired", "lease-identity",
            "business", "publication", "exit", "ownership", "cleanup", "result")
        for case in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp)
                r = dict(self.record, evidence=str(p/"p"/fixtures.WAVE),
                         fallback=str(p/"f"/fixtures.WAVE), private=str(p/"private"))
                (p/"p").mkdir()
                (p/"f").mkdir()
                host = OfflineHost(r, case)
                with patch.object(launcher, "approved_scope", return_value=offline_scope(r)):
                    result = launcher.Launcher(r, host).run()
                self.assertEqual(result["status"], "UNCONFIRMED")
                self.assertLessEqual(host.events.count("create-APP"), 1)
                self.assertLessEqual(host.events.count("create-PG"), 1)
                self.assertTrue((Path(r["evidence"])/"wave.blocked.json").exists())

    def test_failed_or_completed_wave_cannot_restart(self):
        host = OfflineHost(self.record, "ready")
        self.assertEqual(launcher.Launcher(self.record, host).run()["status"], "UNCONFIRMED")
        before = host.events.count("volume")
        self.assertEqual(launcher.Launcher(self.record, host).run()["status"], "UNCONFIRMED")
        self.assertEqual(host.events.count("volume"), before)

    def test_remaining_wave_budget_is_not_reset(self):
        host = OfflineHost(self.record)
        result = launcher.Launcher(self.record, host, clock=lambda:time.monotonic()+28700).run()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertNotIn("create-APP", host.events)

    def test_cancel_between_pg_ready_and_first_app_prevents_app_creation(self):
        host = OfflineHost(self.record)
        ready = host.ready
        def cancel(config):
            value = ready(config)
            (Path(self.record["evidence"])/"cancel.request").write_text("cancel", encoding="utf-8")
            return value
        host.ready = cancel
        self.assertEqual(launcher.Launcher(self.record, host).run()["status"], "UNCONFIRMED")
        self.assertNotIn("create-APP", host.events)

    def test_mount_aliases_are_exact_and_writable_aliases_cannot_hide(self):
        self.assertEqual(runtime.mount_source("S:\\Work\\evidence"),
                         runtime.mount_source("/run/desktop/mnt/host/s/Work/evidence"))
        self.assertEqual(runtime.mount_source("s:/work/evidence"),
                         runtime.mount_source("/host_mnt/s/work/evidence"))
        for path in ("//server/share", "s:/safe/../identity", "relative"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                runtime.mount_source(path)

    def test_pg_command_and_secret_injection_never_include_credential_bytes(self):
        config = fixtures.config()
        args = launcher.pg_create_arguments(config)
        self.assertIn("--network", args)
        self.assertIn("POSTGRES_PASSWORD_FILE=/run/secrets/pg-password", args)
        self.assertNotIn("POSTGRES_PASSWORD=", " ".join(args))
        self.assertEqual(args[-len(runtime.pg_command(config)):], runtime.pg_command(config))

    def test_exact_harness_change_fails_before_any_resource_creation(self):
        facts = dict(head="2"*40, origin_master="1"*40, dirty_paths=[],
                     pinned_sources_verified=True, business_sources_verified=True)
        with patch("scripts.factor02_cpd_admission.repository_facts", return_value=facts), \
             patch.object(supervisor, "docker") as docker, self.assertRaises(ValueError):
            launcher.Host(self.record).identity()
        docker.assert_not_called()

    def test_actual_pg_readiness_rejects_bad_marker_identity_settings_and_allowlist(self):
        config = fixtures.config()
        good = dict(version=17, marker=fixtures.WAVE, system_identifier="123456789",
            shared_buffers=measurement.GIB//2, work_mem=4*1024**2, max_connections=20,
            autovacuum="on")
        cases = [(None, None), ("marker", fixtures.RUN), ("system_identifier", "unknown"),
                 ("version", 16), ("shared_buffers", 1), ("work_mem", 1),
                 ("max_connections", 21), ("autovacuum", "off"), ("databases", "stock_db")]
        for field, value in cases:
            facts = good if field in (None, "databases") else dict(good, **{field:value})
            databases = "template0\ntemplate1\npostgres\nfactor02_control_test"
            if field == "databases":
                databases += "\n"+value
            state = dict(State=dict(Running=True, Pid=123, StartedAt="fixed"), RestartCount=0)
            host = launcher.Host(self.record)
            with self.subTest(field=field), \
                 patch.object(supervisor, "DOCKER_DEADLINE",
                              ContextVar("offline_ready_deadline", default=time.monotonic()+400)), \
                 patch.object(host, "inspect", return_value=state), \
                 patch.object(supervisor, "docker",
                              side_effect=["READY", json.dumps(facts), databases]):
                if field:
                    with self.assertRaises(ValueError):
                        host.ready(config)
                else:
                    self.assertEqual(host.ready(config), "123456789")

    def test_physical_independence_is_not_inferred_from_drive_letters(self):
        values = [dict(drive=d, identity=identity, number=n, offline=False, readonly=False)
                  for d, identity, n in (("S","physical-one",1), ("S","physical-one",1),
                                          ("D","physical-two",0))]
        with patch.object(launcher.subprocess, "run", return_value=SimpleNamespace(
            returncode=0, stdout=json.dumps(values).encode())):
            self.assertEqual(len(launcher.physical_disks("S:/x.vhdx","S:/e","D:/f")), 3)
        values[2].update(identity="physical-one", number=1)
        with patch.object(launcher.subprocess, "run", return_value=SimpleNamespace(
            returncode=0, stdout=json.dumps(values).encode())), self.assertRaises(ValueError):
            launcher.physical_disks("S:/x.vhdx", "S:/e", "D:/f")

    def test_previous_revoked_lease_is_preserved_and_rejected_by_next_run(self):
        cfg = fixtures.config()
        previous = runtime.identity_from_config(cfg)
        path = Path(self.directory.name)/"old-lease.json"
        value = dict(previous.values(), state="REVOKED", observed_epoch=time.time())
        path.write_text(json.dumps(value), encoding="utf-8")
        before = path.read_bytes()
        current = runtime.identity_from_config(dict(cfg, run_id=fixtures.WAVE))
        with self.assertRaises(ValueError):
            measurement.verify_lease(path, fixtures.WAVE, expected=current)
        self.assertEqual(path.read_bytes(), before)

    def test_evidence_failure_keeps_unknown_state_and_no_next_app(self):
        host = OfflineHost(self.record, "evidence")
        result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(result["evidence"], "UNCONFIRMED")
        self.assertEqual(host.events.count("create-APP"), 1)
        self.assertTrue((Path(self.record["evidence"])/"wave.json").exists())

    def test_runtime_environment_tmpfs_pg_command_and_mount_alias_violations(self):
        cfg = fixtures.config()
        helper = fixtures.RuntimeContractTests()
        helper.config = cfg
        expected = runtime.identity_from_config(cfg)
        mutations = (
            lambda a,p: a["Config"].update(Env=[]),
            lambda a,p: a["HostConfig"].update(Tmpfs={}),
            lambda a,p: p["Config"].update(Cmd=["postgres"]),
            lambda a,p: p["Config"].update(Env=["POSTGRES_PASSWORD=forbidden-synthetic"]),
            lambda a,p: p["Mounts"][1].update(RW=True),
            lambda a,p: a["Mounts"].append(dict(Type="bind", Destination="/alias", RW=True,
                                              Source=cfg["identity_host_dir"])),
        )
        for index, mutate in enumerate(mutations):
            app, pg = helper.actual()
            mutate(app, pg)
            with self.subTest(index=index), self.assertRaises(ValueError):
                runtime.verify_runtime(cfg, app, pg, expected)

    def test_v1_v2_pins_keep_historical_blobs_and_v3_binds_current_sources(self):
        from scripts import factor02_cpd_admission as admission

        v2 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v2.json")
                        .read_text(encoding="utf-8"))
        self.assertEqual(v2["sources"], admission.HISTORICAL_V2_PINNED_SOURCES)
        for revision, pins in (
            ("25e01c806f591f2e84bb5b96a39466128b6724ab", admission.HISTORICAL_PINNED_SOURCES),
            ("6a31756d1509767272011e5bc2ae2580fdfda563", v2["sources"])):
            for path, digest in pins.items():
                raw = subprocess.check_output(["git", "show", revision+":"+path], timeout=5)
                self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)
        v3 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v3.json")
                        .read_text(encoding="utf-8"))
        self.assertEqual(v3["sources"], admission.HISTORICAL_V3_PINNED_SOURCES)
        self.assertIs(v3["execution_authorized"], False)
        for path, digest in v3["sources"].items():
            raw = subprocess.check_output([
                "git", "show", "2a19d9567b1a06e9232a2d849c586e65ad80100c:"+path], timeout=5)
            self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)
        v4 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v4.json")
                        .read_text(encoding="utf-8"))
        self.assertEqual(v4["sources"], admission.HISTORICAL_V4_PINNED_SOURCES)
        self.assertIs(v4["execution_authorized"], False)
        for path, digest in v4["sources"].items():
            raw = subprocess.check_output([
                "git", "show", "3b69b5e08a986d3afe93e4896fbe3c6bcbf1894c:"+path], timeout=5)
            self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)
        v5 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v5.json")
                        .read_text(encoding="utf-8"))
        self.assertEqual(v5["sources"], admission.HISTORICAL_V5_PINNED_SOURCES)
        self.assertIs(v5["execution_authorized"], False)
        for path, digest in v5["sources"].items():
            raw = subprocess.check_output([
                "git", "show", "83dd3a588bc0953f45db52de5919989be77b159b:"+path], timeout=5)
            self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)
        v6 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v6.json")
                        .read_text(encoding="utf-8"))
        self.assertEqual(v6["sources"], admission.HISTORICAL_V6_PINNED_SOURCES)
        self.assertEqual(v6["schema"], "factor02.measurement-sources.v6")
        self.assertIs(v6["execution_authorized"], False)
        for path, digest in v6["sources"].items():
            raw = subprocess.check_output([
                "git", "show", "57abe299342345a65585ea91ef7cd9b48f712969:"+path], timeout=5)
            self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)
        v7 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v7.json")
                        .read_text(encoding="utf-8"))
        self.assertEqual(v7["sources"], admission.HISTORICAL_V7_PINNED_SOURCES)
        self.assertEqual(v7["schema"], "factor02.measurement-sources.v7")
        self.assertEqual(v7["historical_contracts"]["v6"],
                         "57abe299342345a65585ea91ef7cd9b48f712969")
        self.assertEqual(v7["purpose"], "OFFLINE_INTEGRITY_ONLY")
        self.assertIs(v7["execution_authorized"], False)
        for path, digest in v7["sources"].items():
            raw = subprocess.check_output([
                "git", "show", "555bfeab244326e70d2e33d9976be4c2e6ac6733:"+path], timeout=5)
            self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)
        v8 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v8.json")
                        .read_text(encoding="utf-8"))
        self.assertEqual(v8["sources"], admission.HISTORICAL_V8_PINNED_SOURCES)
        self.assertEqual(v8["schema"], "factor02.measurement-sources.v8")
        self.assertEqual(v8["historical_contracts"]["v7"],
                         "555bfeab244326e70d2e33d9976be4c2e6ac6733")
        self.assertEqual(v8["purpose"], "OFFLINE_INTEGRITY_ONLY")
        self.assertIs(v8["execution_authorized"], False)
        for path, digest in v8["sources"].items():
            raw = subprocess.check_output([
                "git", "show", "ae162902d000099a2ff34a02099462f31fd13825:"+path], timeout=5)
            self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)
        v9 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v9.json")
                        .read_text(encoding="utf-8"))
        self.assertEqual(v9["sources"], admission.HISTORICAL_V9_PINNED_SOURCES)
        self.assertEqual(v9["schema"], "factor02.measurement-sources.v9")
        self.assertEqual(v9["historical_contracts"], dict(v8["historical_contracts"],
                         v8="ae162902d000099a2ff34a02099462f31fd13825"))
        self.assertEqual(v9["purpose"], "OFFLINE_INTEGRITY_ONLY")
        self.assertIs(v9["execution_authorized"], False)
        for path, digest in v9["sources"].items():
            raw = subprocess.check_output([
                "git", "show", "f5b8974fba0f3f2b1e6a2dbe1a8c6cd099434a78:"+path], timeout=5)
            self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)
        v10 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v10.json")
                         .read_text(encoding="utf-8"))
        self.assertEqual(v10["sources"], admission.HISTORICAL_V10_PINNED_SOURCES)
        self.assertEqual(v10["schema"], "factor02.measurement-sources.v10")
        self.assertEqual(v10["historical_contracts"], dict(v9["historical_contracts"],
                         v9="f5b8974fba0f3f2b1e6a2dbe1a8c6cd099434a78"))
        self.assertEqual(v10["purpose"], "OFFLINE_INTEGRITY_ONLY")
        self.assertIs(v10["execution_authorized"], False)
        for path, digest in v10["sources"].items():
            raw = subprocess.check_output([
                "git", "show", "88716b013fd17f3cfd25524bbb11da1d24e67d6a:"+path], timeout=5)
            self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)
        v11 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v11.json")
                         .read_text(encoding="utf-8"))
        historical_admission = ast.parse(subprocess.check_output(["git", "show",
            "91acc701273c9cb6b32bd078263ca7a2857ba8ea:scripts/factor02_cpd_admission.py"],
            timeout=5))
        historical_pins = next(ast.literal_eval(n.value) for n in historical_admission.body
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
            and n.targets[0].id == "PINNED_SOURCES")
        self.assertEqual(v11["sources"], historical_pins)
        self.assertEqual(v11["schema"], "factor02.measurement-sources.v11")
        self.assertIs(v11["execution_authorized"], False)
        self.assertEqual(v11["purpose"], "OFFLINE_INTEGRITY_ONLY")
        self.assertEqual(v11["historical_contracts"], dict(v10["historical_contracts"],
                         v10="88716b013fd17f3cfd25524bbb11da1d24e67d6a"))
        for path, digest in v11["sources"].items():
            raw = subprocess.check_output(["git", "show",
                "91acc701273c9cb6b32bd078263ca7a2857ba8ea:"+path], timeout=5)
            self.assertEqual(hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), digest)


class ActivationContractTests(unittest.TestCase):
    def test_reviewed_activation_still_rejects_missing_independent_owner_scope(self):
        historical = {}
        for module in (runtime, launcher):
            raw = subprocess.check_output(["git", "show",
                "555bfeab244326e70d2e33d9976be4c2e6ac6733:scripts/"+
                Path(module.__file__).name], timeout=5)
            for node in ast.parse(raw).body:
                if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) \
                        and node.targets[0].id.startswith("APPROVED_"):
                    historical[node.targets[0].id] = ast.literal_eval(node.value)
        self.assertEqual(historical["APPROVED_POLICY_SHA256"], runtime.policy_identity())
        self.assertEqual(historical["APPROVED_WAVE_ID"], "f129cd9d-a474-42b8-9f35-1e25a6052583")
        self.assertEqual(hashlib.sha256(historical["APPROVED_SCOPE_PATH"].encode()).hexdigest(),
                         "22774ab04be0d37245cf96abde813eb4209296f5633fd6a72f956cc9dafbf933")
        self.assertIsNone(runtime.APPROVED_POLICY_SHA256)
        self.assertIsNone(launcher.APPROVED_WAVE_ID)
        self.assertIsNone(launcher.APPROVED_SCOPE_PATH)
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory)/"not-deployed.json"
            host = Mock(spec=launcher.Host)
            with patch.object(runtime, "APPROVED_POLICY_SHA256", runtime.policy_identity()), \
                 patch.object(launcher, "APPROVED_WAVE_ID", fixtures.WAVE), \
                 patch.object(launcher, "APPROVED_SCOPE_PATH", str(missing)):
                with self.assertRaises(FileNotFoundError):
                    launcher.Launcher(dict(wave_id=fixtures.WAVE), host).run()
            self.assertFalse(missing.exists())
            for operation in (host.prepare, host.volume, host.create, host.start, host.persist):
                operation.assert_not_called()

    def test_wave02_preserves_ae162902_closed_historical_authority(self):
        for module, names in ((runtime, ("APPROVED_POLICY_SHA256",)),
                              (launcher, ("APPROVED_WAVE_ID", "APPROVED_SCOPE_PATH"))):
            raw = subprocess.check_output(["git", "show",
                "ae162902d000099a2ff34a02099462f31fd13825:scripts/"+
                Path(module.__file__).name], timeout=5)
            values = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(raw).body
                      if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                      and n.targets[0].id in names}
            self.assertEqual(values, dict.fromkeys(names))

    def test_wave02_rejects_consumed_prior_wave_before_owner_scope_or_mutation(self):
        host = Mock(spec=launcher.Host)
        with patch.object(runtime, "APPROVED_POLICY_SHA256", runtime.policy_identity()), \
             patch.object(launcher, "approved_scope") as scope, self.assertRaisesRegex(
                ValueError, "^F02_WAVE_NOT_AUTHORIZED$"):
            launcher.Launcher(dict(wave_id="f129cd9d-a474-42b8-9f35-1e25a6052583"),
                              host).run()
        scope.assert_not_called()
        for operation in (host.identity, host.prepare, host.volume, host.create, host.start,
                          host.persist):
            operation.assert_not_called()

    def test_wave02_all_executable_safety_functions_match_reviewed_baseline(self):
        verifier = SafetyAstContractTests()
        verifier.setUpClass()
        verifier.assert_modules(verifier.current)

    def test_v7_current_source_integrity_rejects_each_unapproved_source_change(self):
        from scripts import factor02_cpd_admission as admission

        root = Path.cwd()
        self.assertTrue(admission.repository_facts(root)["pinned_sources_verified"])
        read = admission.read_regular
        for relative in admission.PINNED_SOURCES:
            def changed(root, name, target=relative):
                raw = read(root, name)
                return raw+b"\n" if str(name) == target else raw
            with self.subTest(source=relative), patch.object(admission, "read_regular", changed):
                self.assertFalse(admission.repository_facts(root)["pinned_sources_verified"])
        self.assertIsNone(admission.APPROVED_IMAGE_ALLOWLIST)


class FinalSafetyTests(unittest.TestCase):
    setUp = LauncherTests.setUp

    def test_failure_exit_keeps_original_deadline_at_every_provision_boundary(self):
        cases = ("create-PG", "start-PG", "ready", "seal", "create-APP", "bind",
                 "start-APP", "monitor")
        for case in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                r = dict(self.record, evidence=str(Path(tmp)/fixtures.WAVE),
                         fallback=str(Path(tmp)/"fallback"/fixtures.WAVE),
                         private=str(Path(tmp)/"private"))
                Path(r["fallback"]).parent.mkdir()
                host = OfflineHost(r, case)
                stops = []
                host.stop = lambda *a, stops=stops: stops.append(supervisor.DOCKER_DEADLINE.get())
                seal = host.seal
                def sealed(config, host=host, seal=seal):
                    host.event("seal")
                    seal(config)
                host.seal = sealed
                with patch.object(launcher, "approved_scope", return_value=offline_scope(r)):
                    result = launcher.Launcher(r, host).run()
                self.assertEqual(result["status"], "UNCONFIRMED")
                self.assertEqual(len(stops), 1)
                wave = read_json(Path(r["evidence"])/"wave.json")
                self.assertIsNotNone(stops[0])
                self.assertLessEqual(stops[0], wave["started_monotonic"]+28800)
                self.assertLessEqual(host.events.count("create-APP"), 1)
                self.assertIsNone(supervisor.DOCKER_DEADLINE.get())

    def test_lease_revoke_and_stop_failure_do_not_reset_deadline_or_retry(self):
        host = OfflineHost(self.record, "monitor")
        deadlines = []
        def stop(*args):
            deadlines.append(supervisor.DOCKER_DEADLINE.get())
            raise OSError("offline")
        host.stop = stop
        with patch.object(supervisor, "renew_lease", side_effect=OSError("offline")):
            result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["exit"], "UNCONFIRMED")
        self.assertEqual(result["lease_revocation"], "UNCONFIRMED")
        self.assertEqual(len(deadlines), 1)
        self.assertIsNotNone(deadlines[0])
        self.assertEqual(host.events.count("create-APP"), 1)

    def test_provisioning_time_is_included_in_real_monitor_and_cleanup(self):
        host = OfflineHost(self.record)
        mono = [1000.]
        original_sample = sample
        def sampled():
            return dict(original_sample(), sampled=mono[0])
        original_start = host.start
        def start(config, role):
            if role == "APP":
                mono[0] += 100
            original_start(config, role)
        host.start = start
        original_monitor = host.monitor
        def monitor(config):
            end = config["arm_started_monotonic"]+(1800, 2700, 4500)[
                (config["arm_index"]-1)//3]
            self.assertEqual(config["arm_deadline_monotonic"], end)
            self.assertEqual(supervisor.DOCKER_DEADLINE.get(), end)
            self.assertEqual(mono[0]-config["arm_started_monotonic"], 100)
            return original_monitor(config)
        host.monitor = monitor
        verify = measurement.verify_lease
        with patch.object(supervisor, "time", SimpleNamespace(
            monotonic=lambda: mono[0], time=lambda: 1700000000.+mono[0]-1000)), \
             patch(__name__+".sample", side_effect=sampled), \
             patch.object(measurement, "verify_lease", side_effect=lambda *a, **k:
                 verify(*a, **k, now=lambda: 1700000000.+mono[0]-1000)):
            result = launcher.Launcher(self.record, host, clock=lambda: mono[0],
                epoch=lambda: 1700000000.+mono[0]-1000).run()
        self.assertEqual(result["status"], "COMPLETE")
        self.assertEqual(len(host.configs), 9)
        self.assertEqual(host.events.count("cleanup"), 9)

    def test_arm_provision_exhaustion_and_clock_drift_prevent_monitor(self):
        seen = []
        for drift in (False, True):
            with self.subTest(drift=drift), tempfile.TemporaryDirectory() as tmp:
                r = dict(self.record, evidence=str(Path(tmp)/fixtures.WAVE),
                         fallback=str(Path(tmp)/"f"/fixtures.WAVE), private=str(Path(tmp)/"p"))
                Path(r["fallback"]).parent.mkdir()
                host = OfflineHost(r)
                now = [time.monotonic()]
                start = now[0]
                epoch = time.time()
                original = host.start
                def costly(config, role, original=original, now=now, drift=drift):
                    original(config, role)
                    if role == "APP":
                        now[0] += 1800 if not drift else 1
                host.start = costly
                stopped = []
                host.stop = lambda *a, stopped=stopped: stopped.append(
                    supervisor.DOCKER_DEADLINE.get())
                with patch.object(launcher, "approved_scope", return_value=offline_scope(r)):
                    result = launcher.Launcher(r, host, clock=lambda now=now: now[0],
                        epoch=lambda epoch=epoch, now=now, start=start, drift=drift:
                            epoch+(now[0]-start)*(10 if drift else 1)).run()
                self.assertEqual(result["status"], "UNCONFIRMED")
                self.assertNotIn("monitor", host.events)
                self.assertEqual(len(stopped), 1)
                self.assertLessEqual(stopped[0], start+1801)
                seen.append(drift)
        self.assertEqual(seen, [False, True])

    def test_final_persistence_cannot_upgrade_fallback_invalid_or_missing_data(self):
        for mode in ("fallback", "both", "status", "type", "not-written"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                r = dict(self.record, evidence=str(Path(tmp)/fixtures.WAVE),
                         fallback=str(Path(tmp)/"f"/fixtures.WAVE), private=str(Path(tmp)/"p"))
                Path(r["fallback"]).parent.mkdir()
                host = OfflineHost(r)
                original = host.persist
                def persist(name, value, mode=mode, r=r, original=original):
                    if name != "wave.complete.json":
                        return original(name, value)
                    if mode == "both":
                        raise OSError("offline")
                    if mode == "fallback":
                        retained = dict(value, status="UNCONFIRMED", primary_output_failed=True)
                        measurement.write_new(Path(r["fallback"])/name, retained)
                        return retained
                    return {"status":"OTHER"} if mode == "status" else (
                        None if mode == "type" else value)
                host.persist = persist
                with patch.object(launcher, "approved_scope", return_value=offline_scope(r)):
                    result = launcher.Launcher(r, host).run()
                self.assertEqual(result["status"], "UNCONFIRMED")
                self.assertEqual(len(result["arms"]), 9)
                self.assertEqual(host.events.count("cleanup"), 9)
                self.assertEqual(host.events.count("stop"), 1)
                self.assertEqual(host.events.count("create-APP"), 9)
                self.assertEqual(result["exit"], "CONFIRMED")
                if mode == "fallback":
                    self.assertEqual(read_json(Path(r["fallback"])/"wave.complete.json")
                                     ["status"], "UNCONFIRMED")

    def test_ninth_result_or_final_exit_failure_is_not_replayed(self):
        for point in ("result", "stop"):
            with self.subTest(point=point), tempfile.TemporaryDirectory() as tmp:
                r = dict(self.record, evidence=str(Path(tmp)/fixtures.WAVE),
                         fallback=str(Path(tmp)/"f"/fixtures.WAVE), private=str(Path(tmp)/"p"))
                Path(r["fallback"]).parent.mkdir()
                host = OfflineHost(r)
                original = getattr(host, point)
                def fail(config, *args, point=point, host=host, original=original):
                    if point == "stop" or config["arm_index"] == 9:
                        host.event(point)
                        raise OSError("offline")
                    return original(config, *args)
                setattr(host, point, fail)
                with patch.object(launcher, "approved_scope", return_value=offline_scope(r)):
                    result = launcher.Launcher(r, host).run()
                self.assertEqual(result["status"], "UNCONFIRMED")
                self.assertEqual(len(result["arms"]), 8 if point == "result" else 9)
                self.assertEqual(host.events.count("cleanup"), 9)
                self.assertEqual(host.events.count("stop"), 1)
                self.assertEqual(host.events.count("create-APP"), 9)

    def test_cli_exit_code_tracks_actual_launcher_result(self):
        import sys

        for fallback in (False, True):
            with self.subTest(fallback=fallback), tempfile.TemporaryDirectory() as tmp:
                r = dict(self.record, evidence=str(Path(tmp)/fixtures.WAVE),
                         fallback=str(Path(tmp)/"f"/fixtures.WAVE), private=str(Path(tmp)/"p"))
                Path(r["fallback"]).parent.mkdir()
                host = OfflineHost(r)
                original = host.persist
                host.persist = lambda n,v, fallback=fallback, original=original: dict(
                    v, status="UNCONFIRMED") if (
                    fallback and n == "wave.complete.json") else original(n,v)
                real = launcher.Launcher(r, host)
                with patch.object(launcher, "approved_scope", return_value=offline_scope(r)), \
                     patch.object(launcher, "read_record", wraps=launcher.read_record) as reader, \
                     patch("scripts.factor02_runner.execute",
                           side_effect=lambda *args, real=real: real.run()), \
                     patch.object(sys, "argv", ["launcher", "smoke", "--vhdx", "disk",
                                               "--fallback", "backup"]), \
                     patch("builtins.print") as output:
                    actual_read = launcher.read_record._mock_wraps
                    reader.side_effect = lambda p, r=r, actual_read=actual_read, **kw: (
                        r if Path(p).name == "a.json" else actual_read(p, **kw))
                    self.assertEqual(launcher.main(), 2 if fallback else 0)
                    value = json.loads(output.call_args.args[0])
                    self.assertEqual(value["status"], "UNCONFIRMED" if fallback else "COMPLETE")

    def test_failure_receipts_need_readback_and_closure_is_independent(self):
        host = OfflineHost(self.record, "ready")
        host.persist = lambda n,v: dict(v, primary_output_failed=True)
        result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["evidence"], "UNCONFIRMED")
        self.assertEqual(result["wave_closure"], "UNCONFIRMED")
        self.assertEqual(result["status"], "UNCONFIRMED")

    def test_independent_scope_rejects_all_candidate_path_and_digest_changes(self):
        cases = ("evidence", "fallback", "private", "source", "vhdx", "scope_sha256",
                 "harness_sha", "vhdx_identity", "physical_disks", "expires_epoch")
        for key in cases:
            value = ("0"*64 if key == "scope_sha256" else "C:/unapproved/"+fixtures.WAVE)
            if key == "harness_sha":
                value = "2"*40
            host = OfflineHost(self.record)
            with self.subTest(key=key), self.assertRaises((ValueError, TypeError)):
                launcher.Launcher(dict(self.record, **{key:value}), host).run()
            self.assertEqual(host.events, [])

    def test_windows_path_layout_and_parent_escape_are_rejected(self):
        r = dict(self.scope, source="S:/work/project/repo",
            evidence="S:/work/project/repo.codex_tmp/"+fixtures.WAVE,
            private="S:/work/project/repo.codex_tmp/factor02_private/"+fixtures.WAVE,
            fallback="D:/ssh_stock_factor02_fallback/"+fixtures.WAVE, vhdx="S:/docker/disk.vhdx")
        self.assertEqual(len(REAL_SCOPE_PATHS(r)), 5)
        for key, path in (("evidence", "C:/x/"), ("evidence", "S:/other/"),
            ("fallback", "S:/fallback/"), ("fallback", "D:/other/"),
            ("private", "C:/private/"), ("private", r["source"]+"/"),
            ("private", r["evidence"]+"/"), ("source", "S:/replacement/"),
            ("evidence", "S:/work/../escape/")):
            with self.subTest(key=key, path=path), self.assertRaises(ValueError):
                REAL_SCOPE_PATHS(dict(r, **{key:path+fixtures.WAVE}))

    def test_real_approval_gate_is_default_closed_and_rejects_writable_or_replaced_scope(self):
        self.scope_grant.stop()
        with patch.object(launcher, "APPROVED_SCOPE_PATH", None), self.assertRaises(ValueError):
            launcher.approved_scope()
        path = Path(self.directory.name)/"approval.json"
        measurement.write_new(path, dict(schema="factor02.approved-scope.v1",
            owner_approved=True, scope=self.scope, scope_sha256=runtime.digest(self.scope)))
        with patch.object(launcher, "APPROVED_SCOPE_PATH", str(path)), \
             self.assertRaises(ValueError):
            launcher.approved_scope()
        path.chmod(0o444)
        try:
            with patch.object(launcher, "APPROVED_SCOPE_PATH", str(path)):
                self.assertEqual(launcher.approved_scope(), self.scope)
        finally:
            path.chmod(0o600)
        value = read_json(path)
        value["scope_sha256"] = "0"*64
        path.write_text(json.dumps(value), encoding="utf-8")
        path.chmod(0o444)
        try:
            with patch.object(launcher, "APPROVED_SCOPE_PATH", str(path)), \
                 self.assertRaises(ValueError):
                launcher.approved_scope()
        finally:
            path.chmod(0o600)

    def test_expired_stop_cannot_query_or_claim_confirmed_exit(self):
        host = launcher.Host(self.record)
        token = supervisor.DOCKER_DEADLINE.set(time.monotonic()-1)
        try:
            with patch.object(host, "inspect") as inspect, self.assertRaises(ValueError):
                host.stop(dict(app_id="2"*64, pg_id="3"*64), ("APP", "PG"))
            inspect.assert_not_called()
        finally:
            supervisor.DOCKER_DEADLINE.reset(token)

    def test_cleanup_insufficient_budget_does_not_read_reports_or_drop(self):
        observer = object.__new__(supervisor.LiveObservation)
        observer.record = {}
        with patch.object(supervisor, "time", SimpleNamespace(monotonic=lambda: 1000)), \
             self.assertRaises(ValueError):
            observer.cleanup(1039, Mock())

    def test_actual_path_reparse_is_rejected_before_first_write(self):
        from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk

        host = launcher.Host(self.record)
        with patch.object(disk, "checked_host_path", side_effect=ValueError("reparse")), \
             patch.object(supervisor, "host_preflight") as preflight, \
             patch.object(Path, "mkdir") as mkdir, self.assertRaises(ValueError):
            host.prepare()
        preflight.assert_not_called()
        mkdir.assert_not_called()

    def test_physical_identity_change_prevents_first_resource(self):
        from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk

        host = OfflineHost(self.record)
        original = host.preflight
        def replaced():
            value = original()
            value["physical_disks"] = ["6"*64]*3
            return value
        host.preflight = replaced
        result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertNotIn("volume", host.events)
        self.assertNotIn("create-PG", host.events)
        r = dict(self.record, evidence=str(Path(self.directory.name)/"new"/fixtures.WAVE),
                 fallback=str(Path(self.directory.name)/"new-fallback"/fixtures.WAVE),
                 private=str(Path(self.directory.name)/"new-private"))
        with patch.object(launcher, "approved_scope", return_value=offline_scope(r)), \
             patch.object(disk, "checked_host_path"), \
             patch.object(supervisor, "host_preflight", return_value=sample()), \
             patch.object(launcher, "physical_disks", return_value=["6"*64]*3), \
             patch.object(Path, "mkdir") as mkdir, self.assertRaises(ValueError):
            launcher.Host(r).prepare()
        mkdir.assert_not_called()

    def test_final_exit_near_wave_deadline_cannot_claim_success(self):
        host = OfflineHost(self.record)
        mono = [1000.]
        original_create = host.create
        def create(config, role):
            if role == "PG":
                mono[0] += 4300
            return original_create(config, role)
        host.create = create
        def monitor(config):
            mono[0] = config["arm_deadline_monotonic"]-330
            return dict(status="COMPLETE", cleanup="CONFIRMED_OWNED_DATABASE_ABSENT")
        host.monitor = monitor
        limits = []
        def stop(*args):
            limits.append(supervisor.DOCKER_DEADLINE.get())
            mono[0] += 500
        host.stop = stop
        with patch.object(supervisor, "time", SimpleNamespace(
            monotonic=lambda: mono[0], time=lambda: 1700000000.+mono[0]-1000)):
            result = launcher.Launcher(self.record, host, clock=lambda: mono[0],
                epoch=lambda: 1700000000.+mono[0]-1000).run()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(result["exit"], "UNCONFIRMED")
        self.assertEqual(len(result["arms"]), 9)
        self.assertEqual(len(limits), 1)
        self.assertLessEqual(limits[0], 29800)
        self.assertFalse((Path(self.record["evidence"])/"wave.complete.json").exists())


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class StorageOwnershipTests(unittest.TestCase):
    setUp = LauncherTests.setUp

    def real_host(self):
        from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk

        Path(self.record["source"]).mkdir(exist_ok=True)
        Path(self.record["vhdx"]).write_bytes(b"offline-vhdx-identity")
        for target, name, value in ((supervisor, "host_preflight", sample()),
                                   (launcher, "physical_disks", self.record["physical_disks"])):
            mock = patch.object(target, name, return_value=value)
            mock.start()
            self.addCleanup(mock.stop)
        # All actual path checks, mkdirs, writes and readbacks remain in use.
        self.assertTrue(callable(disk.checked_host_path))
        host = launcher.Host(self.record)
        host.identity = Mock()
        host.volume = Mock(side_effect=AssertionError("no resources permitted"))
        host.create = Mock(side_effect=AssertionError("no resources permitted"))
        return host

    def files(self):
        root = Path(self.directory.name)
        return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in root.rglob("*") if p.is_file()}

    def assert_no_resources(self, host):
        host.volume.assert_not_called()
        host.create.assert_not_called()

    def test_preexisting_each_root_and_completed_failed_empty_wave_are_untouched(self):
        host = self.real_host()
        for key, name in (("evidence", None), ("fallback", None), ("private", None),
                          ("evidence", "wave.complete.json"),
                          ("evidence", "wave.blocked.json")):
            with self.subTest(key=key, historical=name):
                path = Path(self.record[key])
                path.mkdir()
                if name:
                    measurement.write_new(path/name, dict(status="HISTORICAL"))
                before = self.files()
                with patch.object(host, "persist", wraps=host.persist) as persist:
                    value = launcher.Launcher(self.record, host).run()
                self.assertEqual(value["status"], "UNCONFIRMED")
                self.assertEqual(host.owned, {})
                persist.assert_not_called()
                self.assertEqual(self.files(), before)
                self.assert_no_resources(host)
                # Only fixture artifacts are removed between independent subcases.
                if name:
                    (path/name).unlink()
                path.rmdir()

    def test_storage_admission_failure_before_first_write_has_no_persist_attempt(self):
        host = self.real_host()
        before = self.files()
        with patch.object(host, "authorized_storage", side_effect=ValueError("offline")), \
             patch.object(host, "persist", wraps=host.persist) as persist:
            result = launcher.Launcher(self.record, host).run()
        persist.assert_not_called()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(self.files(), before)
        self.assert_no_resources(host)

    def test_partial_creation_writes_only_proven_primary(self):
        host = self.real_host()
        actual = Path.mkdir
        def mkdir(path, *args, **kwargs):
            if path == Path(self.record["fallback"]):
                raise OSError("offline")
            return actual(path, *args, **kwargs)
        with patch.object(Path, "mkdir", mkdir):
            result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(set(host.owned), {"evidence"})
        self.assertTrue((Path(self.record["evidence"])/"launcher.failure.json").exists())
        self.assertFalse(Path(self.record["fallback"]).exists())
        self.assertFalse(Path(self.record["private"]).exists())
        self.assert_no_resources(host)

    def test_unknown_mkdir_result_is_never_adopted(self):
        host = self.real_host()
        actual = Path.mkdir
        def mkdir(path, *args, **kwargs):
            actual(path, *args, **kwargs)
            if path == Path(self.record["evidence"]):
                raise OSError("result unknown")
        with patch.object(Path, "mkdir", mkdir):
            result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(host.owned, {})
        self.assertEqual(list(Path(self.record["evidence"]).iterdir()), [])
        self.assertFalse(Path(self.record["fallback"]).exists())
        self.assert_no_resources(host)

    def test_reentry_same_host_drops_previous_ownership_without_historical_writes(self):
        host = self.real_host()
        # Owned storage is consumed, but no Docker resource is created.
        with patch.object(host, "preflight", side_effect=ValueError("offline")):
            first = launcher.Launcher(self.record, host).run()
            before = self.files()
            with patch.object(host, "persist", wraps=host.persist) as persist:
                second = launcher.Launcher(self.record, host).run()
        self.assertEqual(first["status"], second["status"])
        self.assertEqual(second["status"], "UNCONFIRMED")
        self.assertEqual(host.owned, {})
        persist.assert_not_called()
        self.assertEqual(self.files(), before)
        self.assert_no_resources(host)

    def prepared(self):
        host = self.real_host()
        host.begin_invocation()
        host.prepare()
        return host

    def retained(self, host, name="fallback-probe.json"):
        result = host.persist(name, dict(status="COMPLETE", arms=[1, 2, 3]))
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertTrue(result["primary_output_failed"])
        self.assertIn(result["primary_error_code"], {
            "F02_OUTPUT_IDENTITY", "F02_OUTPUT_WRITE", "F02_OUTPUT_READBACK"})
        self.assertEqual(read_json(Path(self.record["fallback"])/name), result)
        self.assert_no_resources(host)
        return result

    def test_primary_inaccessible_does_not_precheck_block_owned_fallback(self):
        host = self.prepared()
        real = host.directory_identity
        def identity(path):
            if Path(path) == Path(self.record["evidence"]):
                raise PermissionError("offline")
            return real(path)
        with patch.object(host, "directory_identity", side_effect=identity):
            self.retained(host)
        self.assertFalse((Path(self.record["evidence"])/"fallback-probe.json").exists())

    def test_actual_primary_write_and_readback_failures_retain_safe_classification(self):
        host = self.prepared()
        actual = launcher.write_new
        for mode in ("write", "readback"):
            def write(path, value, mode=mode):
                if Path(path).parent == Path(self.record["evidence"]):
                    if mode == "write":
                        raise OSError("password=must-never-appear")
                    return actual(path, dict(status="INVALID"))
                return actual(path, value)
            with self.subTest(mode=mode), patch.object(launcher, "write_new", side_effect=write):
                result = self.retained(host, mode+".json")
                self.assertNotIn("must-never-appear", json.dumps(result))
                self.assertEqual(result["primary_error_code"],
                                 "F02_OUTPUT_"+("WRITE" if mode == "write" else "READBACK"))

    def test_primary_replacement_preserves_old_and_new_content_and_uses_owned_backup(self):
        host = self.prepared()
        primary = Path(self.record["evidence"])
        old = primary.with_name("held-primary")
        primary.rename(old)
        primary.mkdir()
        measurement.write_new(primary/"wave.complete.json", dict(status="HISTORICAL"))
        before = self.files()
        self.retained(host)
        after = self.files()
        self.assertEqual({k:v for k,v in after.items() if not k.endswith("fallback-probe.json")},
                         before)

    def test_unowned_changed_or_failed_fallback_cannot_persist(self):
        host = self.prepared()
        actual = launcher.write_new
        primary_fact = host.owned.pop("evidence")
        backup_fact = host.owned.pop("fallback")
        with self.assertRaises(OSError):
            host.persist("unowned.json", dict(status="COMPLETE"))
        self.assertFalse((Path(self.record["fallback"])/"unowned.json").exists())
        host.owned["fallback"] = backup_fact
        fallback = Path(self.record["fallback"])
        fallback.rename(fallback.with_name("old-fallback"))
        fallback.mkdir()
        with self.assertRaises(OSError):
            host.persist("changed.json", dict(status="COMPLETE"))
        self.assertEqual(list(fallback.iterdir()), [])
        # A restored exact owned directory is still required; no adoption of replacement.
        fallback.rmdir()
        fallback.with_name("old-fallback").rename(fallback)
        with patch.object(launcher, "write_new", side_effect=OSError("offline")), \
             self.assertRaises(OSError):
            host.persist("failed.json", dict(status="COMPLETE"))
        self.assertFalse((fallback/"failed.json").exists())
        host.owned["evidence"] = primary_fact
        self.assertTrue(callable(actual))
        self.assert_no_resources(host)

    def test_fallback_physical_identity_must_remain_independent(self):
        host = self.prepared()
        host.owned.pop("evidence")
        with patch.object(host, "storage_disks", return_value=["4"*64]*3), \
             self.assertRaises(OSError):
            host.persist("not-independent.json", dict(status="COMPLETE"))
        self.assertFalse((Path(self.record["fallback"])/"not-independent.json").exists())

    def test_both_inaccessible_directories_leave_no_false_receipt(self):
        host = self.prepared()
        before = self.files()
        with patch.object(host, "directory_identity", side_effect=PermissionError("offline")), \
             self.assertRaises(OSError):
            host.persist("both-unavailable.json", dict(status="COMPLETE"))
        self.assertEqual(self.files(), before)
        self.assert_no_resources(host)

    def test_primary_replacement_during_write_is_unconfirmed_on_owned_backup(self):
        host = self.prepared()
        actual = launcher.write_new
        primary = Path(self.record["evidence"])
        def write(path, value):
            actual(path, value)
            if Path(path).parent == primary:
                primary.rename(primary.with_name("changed-during-write"))
                primary.mkdir()
        with patch.object(launcher, "write_new", side_effect=write):
            self.retained(host)
        self.assertEqual(list(primary.iterdir()), [])

    def test_expired_persistence_budget_rejects_both_channels_without_extension(self):
        host = self.prepared()
        before = self.files()
        limit = time.monotonic()-1
        token = supervisor.DOCKER_DEADLINE.set(limit)
        try:
            with self.assertRaises(OSError):
                host.persist("expired.json", dict(status="COMPLETE"))
            self.assertEqual(supervisor.DOCKER_DEADLINE.get(), limit)
        finally:
            supervisor.DOCKER_DEADLINE.reset(token)
        self.assertEqual(self.files(), before)

    def test_reparse_replacement_rejects_every_supervisor_write_and_lease_replace(self):
        from scripts.diagnostics import factor_recovery_r6_host_disk_guard as disk

        host = self.prepared()
        primary = Path(self.record["evidence"])
        actual = Path.lstat
        def metadata(path, *args, **kwargs):
            value = actual(path, *args, **kwargs)
            if path == primary:
                return SimpleNamespace(st_mode=value.st_mode, st_file_attributes=0x400)
            return value
        before = self.files()
        token = supervisor.OUTPUT_GUARD.set(host.guard_output)
        try:
            with patch.object(Path, "lstat", metadata):
                for name in ("claim-1.json", "wave.complete.json", "lease-1.pending"):
                    with self.subTest(name=name), self.assertRaises(ValueError):
                        supervisor.write_new(primary/name, dict(status="COMPLETE"))
                with patch.object(supervisor.os, "replace") as replace, \
                     self.assertRaises(ValueError):
                    supervisor.renew_lease(primary/"lease-1.json", dict(state="ADMITTED"))
                replace.assert_not_called()
                self.retained(host, "reparse.json")
        finally:
            supervisor.OUTPUT_GUARD.reset(token)
        after = self.files()
        self.assertEqual({k:v for k,v in after.items() if not k.endswith("reparse.json")}, before)
        self.assertTrue(callable(disk.checked_host_path))

    def test_identity_change_during_partial_prepare_never_writes_replacement(self):
        host = self.real_host()
        original = host.create_directory
        def create(key, **kwargs):
            path = original(key, **kwargs)
            if key == "fallback":
                primary = Path(self.record["evidence"])
                primary.rename(primary.with_name("original-primary"))
                primary.mkdir()
            return path
        with patch.object(host, "create_directory", side_effect=create):
            result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(list(Path(self.record["evidence"]).iterdir()), [])
        self.assertEqual(result["wave_closure"], "UNCONFIRMED")
        self.assertEqual(read_json(Path(self.record["fallback"])/"wave.blocked.json")
                         ["status"], "UNCONFIRMED")
        self.assert_no_resources(host)

    def test_private_secret_and_identity_writes_reject_changed_private_root(self):
        host = self.prepared()
        config = dict(arm_index=1,
                      identity_host_dir=str(Path(self.record["private"])/"identity-1"))
        host.seal(config)
        private = Path(self.record["private"])
        private.rename(private.with_name("held-private"))
        private.mkdir()
        (private/"secrets").mkdir()
        (private/"identity-1").mkdir()
        for path in (private/"secrets"/"pg-password", private/"identity-1"/"identity.json"):
            with self.subTest(path=path.name), self.assertRaises(ValueError):
                host.guard_output(path)
        self.assertEqual(list((private/"secrets").iterdir()), [])
        self.assertEqual(list((private/"identity-1").iterdir()), [])

    def test_primary_readback_unconfirmed_cannot_replay_or_duplicate_cleanup(self):
        host = OfflineHost(self.record)
        actual = host.write_output
        def output(path, value):
            if Path(path) == Path(self.record["evidence"])/"wave.complete.json":
                # The actual independent channel method handles write/readback failure.
                with patch.object(launcher, "read_record", return_value={"status":"INVALID"}):
                    return actual(path, value)
            return actual(path, value)
        host.write_output = output
        result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(len(result["arms"]), 9)
        self.assertEqual(host.events.count("create-APP"), 9)
        self.assertEqual(host.events.count("cleanup"), 9)
        self.assertEqual(host.events.count("stop"), 1)
        self.assertEqual(read_json(Path(self.record["fallback"])/"wave.complete.json")
                         ["primary_error_code"], "F02_OUTPUT_READBACK")


class SupervisorPersistenceTests(unittest.TestCase):
    setUp = LauncherTests.setUp
    real_host = StorageOwnershipTests.real_host
    prepared = StorageOwnershipTests.prepared
    files = StorageOwnershipTests.files
    assert_no_resources = StorageOwnershipTests.assert_no_resources

    def persist(self, host, name, value):
        guard = supervisor.OUTPUT_GUARD.set(host.guard_output)
        writer = supervisor.RESULT_WRITER.set(host.write_output)
        try:
            return supervisor.persist_result(Path(self.record["evidence"])/name,
                                             self.record["fallback"], value)
        finally:
            supervisor.RESULT_WRITER.reset(writer)
            supervisor.OUTPUT_GUARD.reset(guard)

    def report(self):
        return dict(status="COMPLETE", run_id=fixtures.RUN, wave_id=fixtures.WAVE,
                    arm_index=1, cleanup="RETAINED", docker_failures=[dict(
                        docker_operation="stats", stderr_class="OTHER", return_code=1)])

    def test_default_supervisor_reuses_known_guard_classification_and_full_diagnostics(self):
        host = self.prepared()
        actual = host.guard_output
        for code in sorted(supervisor.OUTPUT_ERROR_CODES):
            def guard(path, code=code):
                if Path(path).parent == Path(self.record["evidence"]):
                    raise ValueError(code)
                return actual(path)
            with self.subTest(code=code), patch.object(host, "guard_output", side_effect=guard):
                result = self.persist(host, code+".json", self.report())
            self.assertEqual(result["status"], "UNCONFIRMED")
            self.assertEqual(result["primary_error_code"], code)
            self.assertEqual(result["docker_failures"], self.report()["docker_failures"])
            self.assertEqual(result["run_id"], fixtures.RUN)
            self.assertEqual(result["wave_id"], fixtures.WAVE)
            self.assertEqual(read_json(Path(self.record["fallback"])/(code+".json")), result)
        self.assert_no_resources(host)

    def test_inaccessible_primary_uses_owned_independent_backup(self):
        host = self.prepared()
        original = host.directory_identity
        def identity(path):
            if Path(path) == Path(self.record["evidence"]):
                raise PermissionError("synthetic private detail")
            return original(path)
        with patch.object(host, "directory_identity", side_effect=identity):
            result = self.persist(host, "unavailable.json", self.report())
        self.assertEqual(result["primary_error_code"], "F02_OUTPUT_IDENTITY")
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertNotIn("private detail", json.dumps(result))

    def test_actual_write_and_readback_failures_cannot_report_complete(self):
        host = self.prepared()
        actual = launcher.write_new
        for mode in ("write", "readback"):
            def write(path, value, mode=mode):
                if Path(path).parent == Path(self.record["evidence"]):
                    if mode == "write":
                        raise OSError("synthetic private detail")
                    return actual(path, dict(status="INVALID"))
                return actual(path, value)
            with self.subTest(mode=mode), patch.object(launcher, "write_new", side_effect=write):
                result = self.persist(host, mode+".json", self.report())
            self.assertEqual(result["primary_error_code"],
                             "F02_OUTPUT_"+("WRITE" if mode == "write" else "READBACK"))
            self.assertEqual(result["status"], "UNCONFIRMED")

    def test_unowned_primary_has_zero_writes_and_owned_backup_remains_independent(self):
        host = self.prepared()
        host.owned.pop("evidence")
        before = self.files()
        result = self.persist(host, "unowned-primary.json", self.report())
        self.assertEqual(result["primary_error_code"], "F02_OUTPUT_UNOWNED")
        after = self.files()
        self.assertEqual({k:v for k,v in after.items() if not k.endswith("unowned-primary.json")},
                         before)
        self.assertFalse((Path(self.record["evidence"])/"unowned-primary.json").exists())

    def test_unowned_changed_or_failed_backup_cannot_report_success(self):
        host = self.prepared()
        host.owned.pop("evidence")
        backup = host.owned.pop("fallback")
        with self.assertRaises(OSError):
            self.persist(host, "unowned.json", self.report())
        host.owned["fallback"] = backup
        path = Path(self.record["fallback"])
        path.rename(path.with_name("held-fallback"))
        path.mkdir()
        with self.assertRaises(OSError):
            self.persist(host, "changed.json", self.report())
        self.assertEqual(list(path.iterdir()), [])
        path.rmdir()
        path.with_name("held-fallback").rename(path)
        with patch.object(launcher, "write_new", side_effect=OSError("synthetic")), \
             self.assertRaises(OSError):
            self.persist(host, "failed.json", self.report())
        self.assertFalse((path/"failed.json").exists())

    def test_expired_deadline_rejects_both_channels_without_extra_budget(self):
        host = self.prepared()
        before = self.files()
        end = time.monotonic()-1
        token = supervisor.DOCKER_DEADLINE.set(end)
        try:
            with self.assertRaises(OSError):
                self.persist(host, "expired.json", self.report())
            self.assertEqual(supervisor.DOCKER_DEADLINE.get(), end)
        finally:
            supervisor.DOCKER_DEADLINE.reset(token)
        self.assertEqual(self.files(), before)

    def test_unknown_valueerror_and_programming_errors_never_blindly_fallback(self):
        host = self.prepared()
        before = self.files()
        for error in (ValueError("synthetic unknown business input"),
                      RuntimeError("synthetic unknown implementation error")):
            with self.subTest(kind=type(error).__name__), \
                 patch.object(host, "guard_output", side_effect=error), \
                 self.assertRaises(type(error)):
                self.persist(host, "unknown.json", self.report())
        with self.assertRaises(ValueError):
            self.persist(host, "invalid-business-value.json", dict(self.report(), bad=float("nan")))
        self.assertEqual(self.files(), before)

    def test_finite_legacy_guard_errors_and_corrupt_readback_are_safe(self):
        host = self.prepared()
        actual = host.guard_output
        for index, code in enumerate(sorted(supervisor.OUTPUT_GUARD_ERRORS)):
            def guard(path, code=code):
                if Path(path).parent == Path(self.record["evidence"]):
                    raise ValueError(code)
                return actual(path)
            with self.subTest(code=code), patch.object(host, "guard_output", side_effect=guard):
                result = self.persist(host, f"known-{index}.json", self.report())
            self.assertEqual(result["primary_error_code"], supervisor.OUTPUT_GUARD_ERRORS[code])
        actual_write = launcher.write_new
        def corrupt(path, value):
            if Path(path).parent == Path(self.record["evidence"]):
                Path(path).write_bytes(b"not-json")
            else:
                actual_write(path, value)
        with patch.object(launcher, "write_new", side_effect=corrupt):
            result = self.persist(host, "corrupt.json", self.report())
        self.assertEqual(result["primary_error_code"], "F02_OUTPUT_READBACK")

    def test_normal_primary_and_standalone_supervisor_contract_are_preserved(self):
        host = self.prepared()
        value = self.report()
        self.assertEqual(self.persist(host, "normal.json", value), value)
        self.assertEqual(read_json(Path(self.record["evidence"])/"normal.json"), value)
        self.assertFalse((Path(self.record["fallback"])/"normal.json").exists())
        path = Path(self.directory.name)/"standalone.json"
        self.assertIsNone(supervisor.OUTPUT_GUARD.get())
        self.assertIsNone(supervisor.RESULT_WRITER.get())
        self.assertEqual(supervisor.persist_result(path, self.record["fallback"], value), value)
        self.assertEqual(read_json(path), value)

    def test_actual_launcher_monitor_persists_detailed_arm_on_guarded_output_failure(self):
        host = OfflineHost(self.record)
        original = host.guard_output
        def guard(path):
            if (Path(path).name == "supervisor-1.json"
                    and Path(path).parent == Path(self.record["evidence"])):
                raise ValueError("F02_OUTPUT_IDENTITY")
            return original(path)
        host.guard_output = guard
        result = launcher.Launcher(self.record, host).run()
        retained = read_json(Path(self.record["fallback"])/"supervisor-1.json")
        self.assertEqual(result["status"], retained["status"])
        self.assertEqual(retained["status"], "UNCONFIRMED")
        self.assertEqual(retained["primary_error_code"], "F02_OUTPUT_IDENTITY")
        self.assertEqual(retained["run_id"], host.configs[0]["run_id"])
        self.assertEqual(retained["arm_index"], 1)
        self.assertIn("samples", retained)
        self.assertIn("observer_sql_calls", retained)
        self.assertEqual(host.events.count("create-APP"), 1)
        self.assertEqual(host.events.count("cleanup"), 1)
        self.assertEqual(host.events.count("stop"), 1)
        self.assertIsNone(supervisor.RESULT_WRITER.get())
        self.assertIsNone(supervisor.OUTPUT_GUARD.get())

    def test_initial_admission_backup_is_not_primary_wave_closure(self):
        host = OfflineHost(self.record)
        original = host.guard_output
        def guard(path):
            if Path(path).name.startswith("claim-") or Path(path).name in (
                "lease-1.pending", "supervisor-1.json", "wave.blocked.json"):
                if Path(path).parent == Path(self.record["evidence"]):
                    raise ValueError("F02_OUTPUT_IDENTITY")
            return original(path)
        host.guard_output = guard
        actual_monitor = host.monitor
        arm_results = []
        def monitor(config):
            result = actual_monitor(config)
            arm_results.append(result)
            return result
        host.monitor = monitor
        result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["status"], "UNCONFIRMED")
        self.assertEqual(arm_results[0]["wave_closure"], "UNCONFIRMED")
        self.assertEqual(arm_results[0]["receipt_persistence"], "FALLBACK_CONFIRMED")
        self.assertEqual(arm_results[0]["primary_error_code"], "F02_OUTPUT_IDENTITY")
        retained = read_json(Path(self.record["fallback"])/"supervisor-1.json")
        self.assertEqual(retained["failure_stage"], "CLAIM")
        self.assertEqual(retained["wave_closure"], "UNCONFIRMED")
        self.assertEqual(host.events.count("create-APP"), 1)
        self.assertEqual(host.events.count("cleanup"), 0)
        self.assertEqual(host.events.count("stop"), 1)

    def test_launcher_restores_both_contexts_after_normal_and_exceptional_exit(self):
        prior_guard, prior_writer = Mock(), Mock()
        gt = supervisor.OUTPUT_GUARD.set(prior_guard)
        wt = supervisor.RESULT_WRITER.set(prior_writer)
        try:
            host = OfflineHost(self.record)
            result = launcher.Launcher(self.record, host).run()
            self.assertEqual(result["status"], "COMPLETE")
            self.assertIs(supervisor.OUTPUT_GUARD.get(), prior_guard)
            self.assertIs(supervisor.RESULT_WRITER.get(), prior_writer)
            # Reentry is rejected before mutation and also restores the caller's context.
            result = launcher.Launcher(self.record, host).run()
            self.assertEqual(result["status"], "UNCONFIRMED")
            self.assertIs(supervisor.OUTPUT_GUARD.get(), prior_guard)
            self.assertIs(supervisor.RESULT_WRITER.get(), prior_writer)
            prior_guard.assert_not_called()
            prior_writer.assert_not_called()
        finally:
            supervisor.RESULT_WRITER.reset(wt)
            supervisor.OUTPUT_GUARD.reset(gt)


class PgReadinessRegressionTests(unittest.TestCase):
    setUp = LauncherTests.setUp

    def good(self):
        return dict(version=17, marker=fixtures.WAVE, system_identifier="123456789",
            shared_buffers=measurement.GIB//2, work_mem=4*1024**2, max_connections=20,
            autovacuum="on")

    def readiness(self, states=("READY",), *, facts=None, databases=None, inspect=None,
                  outer=400, cancelled=False, query_error=None):
        host, clock, events = launcher.Host(self.record), [0.0], []
        if cancelled:
            p = Path(self.record["evidence"])
            p.mkdir()
            (p/"cancel.request").write_text("cancel", encoding="utf-8")
        value = dict(State=dict(Running=True, Pid=123, StartedAt="fixed"), RestartCount=0)
        states = iter(states)
        last = ["WAIT"]
        def docker(*args, **kwargs):
            events.append(("probe", supervisor.DOCKER_DEADLINE.get(), args))
            last[0] = next(states, last[0])
            if isinstance(last[0], Exception):
                raise last[0]
            return last[0]
        def query(*args):
            events.append(("sql", supervisor.ADMISSION_STAGE.get()))
            if query_error:
                raise query_error
            return (json.dumps(self.good() if facts is None else facts) if len(
                [e for e in events if e[0] == "sql"]) == 1 else
                ("template0\ntemplate1\npostgres\nfactor02_control_test"
                 if databases is None else databases))
        observer = Mock()
        observer.query.side_effect = query
        def sleep(seconds):
            clock[0] += seconds
        dt = supervisor.DOCKER_DEADLINE.set(outer)
        st = supervisor.ADMISSION_STAGE.set("HOST_PREFLIGHT")
        prior_targets = {"APP": "9"*64}
        tt = supervisor.DOCKER_TARGETS.set(prior_targets)
        try:
            with patch.object(host, "inspect", side_effect=inspect,
                              return_value=value if inspect is None else None), \
                 patch.object(supervisor, "docker", side_effect=docker), \
                 patch.object(supervisor, "LiveObservation", return_value=observer), \
                 patch.object(launcher.time, "monotonic", side_effect=lambda: clock[0]), \
                 patch.object(launcher.time, "sleep", side_effect=sleep):
                try:
                    result = host.ready(fixtures.config())
                except Exception as exc:
                    result = exc
            self.assertEqual(supervisor.DOCKER_DEADLINE.get(), outer)
            self.assertEqual(supervisor.ADMISSION_STAGE.get(), "HOST_PREFLIGHT")
            self.assertIs(supervisor.DOCKER_TARGETS.get(), prior_targets)
            return result, events, clock[0]
        finally:
            supervisor.DOCKER_TARGETS.reset(tt)
            supervisor.ADMISSION_STAGE.reset(st)
            supervisor.DOCKER_DEADLINE.reset(dt)

    def test_only_final_ready_then_actual_control_sql_can_pass(self):
        result, events, elapsed = self.readiness(("WAIT", "WAIT", "READY"))
        self.assertEqual(result, "123456789")
        self.assertEqual([e[0] for e in events], ["probe"]*3+["sql"]*2)
        self.assertEqual(elapsed, 0.4)
        self.assertTrue(all(e[1] == 60 for e in events if e[0] == "probe"))
        self.assertTrue(all(e[2][-1] == supervisor.PG_READINESS_PROBE
                            for e in events if e[0] == "probe"))

    def test_readiness_keeps_original_sixty_seconds_and_exit_reserve(self):
        for outer, duration in ((400, 60), (350, 20)):
            with self.subTest(outer=outer):
                result, events, elapsed = self.readiness(outer=outer, states=("WAIT",))
                self.assertIsInstance(result, ValueError)
                self.assertEqual(str(result), "F02_PG_READINESS_TIMEOUT")
                self.assertAlmostEqual(elapsed, duration)
                self.assertFalse(any(e[0] == "sql" for e in events))
                self.assertTrue(all(e[1] == duration for e in events))

    def test_insufficient_exit_budget_and_cancel_refuse_before_probe(self):
        for outer, cancel, code in ((330, False, "F02_PG_READINESS_BUDGET"),
                                     (400, True, "F02_USER_CANCEL")):
            with self.subTest(code=code):
                result, events, _ = self.readiness(outer=outer, cancelled=cancel)
                self.assertEqual(str(result), code)
                self.assertEqual(events, [])

    def test_expired_owner_scope_refuses_before_probe(self):
        self.record["expires_epoch"] = time.time()-1
        result, events, _ = self.readiness()
        self.assertEqual(str(result), "F02_DEADLINE")
        self.assertEqual(events, [])

    def test_unknown_probe_or_docker_failure_has_no_retry_or_sql(self):
        for state in ("", "unknown secret token", ValueError("F02_DOCKER_UNAVAILABLE"),
                      PermissionError("secret"), RuntimeError("credential")):
            with self.subTest(kind=type(state).__name__):
                result, events, _ = self.readiness((state, "READY"))
                self.assertIsInstance(result, Exception)
                self.assertEqual([e[0] for e in events], ["probe"])

    def test_exited_restarted_or_changed_pg_fails_without_control_sql(self):
        good = dict(State=dict(Running=True, Pid=123, StartedAt="fixed"), RestartCount=0)
        cases = [dict(good, State=dict(Running=False, Pid=0, StartedAt="fixed")),
                 dict(good, RestartCount=1), ValueError("F02_IMAGE_IDENTITY"),
                 [good, dict(good, State=dict(Running=True, Pid=456, StartedAt="new"))]]
        for value in cases:
            with self.subTest(value_type=type(value).__name__):
                inspect = value if isinstance(value, (Exception, list)) else lambda *a, v=value: v
                result, events, _ = self.readiness(inspect=inspect)
                self.assertIsInstance(result, ValueError)
                self.assertFalse(any(e[0] == "sql" for e in events))

    def test_every_configuration_and_database_mismatch_is_immediate(self):
        for field, value in (("marker", fixtures.RUN), ("system_identifier", "bad"),
                ("version", 16), ("shared_buffers", 1), ("work_mem", 1),
                ("max_connections", 1), ("autovacuum", "off")):
            with self.subTest(field=field):
                result, events, _ = self.readiness(facts=dict(self.good(), **{field:value}))
                self.assertEqual(str(result), "F02_PG_CONFIGURATION")
                self.assertEqual(result.factor02_failure_stage, "PG_CONFIGURATION")
                self.assertEqual(len([e for e in events if e[0] == "sql"]), 1)
        result, _, _ = self.readiness(databases="stock_db")
        self.assertEqual(str(result), "F02_UNEXPECTED_DATABASES")
        self.assertEqual(result.factor02_failure_stage, "PG_DATABASE_ALLOWLIST")

    def test_control_query_failure_is_not_replayed(self):
        result, events, _ = self.readiness(query_error=ValueError("F02_DOCKER_UNAVAILABLE"))
        self.assertEqual(result.factor02_failure_stage, "PG_IDENTITY_QUERY")
        self.assertEqual([e[0] for e in events], ["probe", "sql"])

    def test_real_launcher_calls_real_ready_before_any_app_create(self):
        for ready, changed in ((False, False), (True, False), (True, True)):
            with self.subTest(ready=ready, changed=changed), tempfile.TemporaryDirectory() as tmp:
                r = dict(self.record, evidence=str(Path(tmp)/"p"/fixtures.WAVE),
                    fallback=str(Path(tmp)/"f"/fixtures.WAVE), private=str(Path(tmp)/"private"))
                Path(r["evidence"]).parent.mkdir()
                Path(r["fallback"]).parent.mkdir()
                host = OfflineHost(r)
                host.ready = types.MethodType(launcher.Host.ready, host)
                inspect = host.inspect
                def actual(config, role, inspect=inspect):
                    if role == "PG" and "app_id" not in config:
                        fixture = fixtures.RuntimeContractTests()
                        fixture.config = dict(fixtures.config(), **config)
                        _, value = fixture.actual()
                    else:
                        value = inspect(config, role)
                    if role == "PG":
                        value.update(State=dict(Running=True, Pid=123, StartedAt="fixed"),
                                     RestartCount=0)
                    return value
                host.inspect = actual
                observer = Mock()
                observer.query.side_effect = [json.dumps(dict(self.good(), marker=fixtures.RUN)
                    if changed else self.good()),
                    "template0\ntemplate1\npostgres\nfactor02_control_test"]
                with patch.object(launcher, "approved_scope", return_value=offline_scope(r)), \
                     patch.object(supervisor, "docker", return_value="READY" if ready else "bad"), \
                     patch.object(supervisor, "LiveObservation", return_value=observer):
                    result = launcher.Launcher(r, host).run()
                if ready and not changed:
                    self.assertIn("create-APP", host.events)
                else:
                    self.assertNotIn("create-APP", host.events)
                    self.assertEqual(result["status"], "UNCONFIRMED")
                    self.assertFalse(any(Path(r["evidence"]).glob("lease-*.json")))

    def test_primary_error_survives_exit_failure_and_untrusted_text_is_hidden(self):
        host = OfflineHost(self.record)
        host.ready = Mock(side_effect=RuntimeError("postgresql://secret:password@external"))
        host.stop = Mock(side_effect=PermissionError("private token"))
        result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["error_class"], "RuntimeError")
        self.assertEqual(result["error_code"], "F02_PG_FINAL_READINESS_FAILED")
        self.assertEqual(result["failure_stage"], "PG_FINAL_READINESS")
        self.assertEqual(result["exit"], "UNCONFIRMED")
        self.assertEqual(result["exit_failure"]["error_class"], "PermissionError")
        self.assertNotIn("secret", json.dumps(result))
        self.assertNotIn("password", json.dumps(result))
        self.assertNotIn("private token", json.dumps(result))
        self.assertGreaterEqual(result["termination"]["elapsed_seconds"],
                                result["first_failure"]["elapsed_seconds"])

    def test_launcher_restores_stage_targets_failure_list_and_deadline(self):
        for fail in (None, "ready", "identity-diagnostic"):
            with self.subTest(fail=fail), tempfile.TemporaryDirectory() as tmp:
                r = dict(self.record, evidence=str(Path(tmp)/"p"/fixtures.WAVE),
                    fallback=str(Path(tmp)/"f"/fixtures.WAVE), private=str(Path(tmp)/"private"))
                Path(r["evidence"]).parent.mkdir()
                Path(r["fallback"]).parent.mkdir()
                contexts = [(supervisor.ADMISSION_STAGE, "CLAIM"),
                            (supervisor.DOCKER_TARGETS, {"PG":"9"*64}),
                            (supervisor.DOCKER_FAILURES, [{"old":"unchanged"}]),
                            (supervisor.DOCKER_DEADLINE, 123)]
                tokens = [(var, var.set(value)) for var, value in contexts]
                try:
                    host = OfflineHost(r, fail)
                    def identity_failure():
                        raise supervisor.record_docker_failure(ValueError("F02_DOCKER_UNAVAILABLE"),
                            ("info",), code=1, started=time.monotonic(), timeout=5,
                            stdout=b"", stderr=b"cannot connect to the docker daemon")
                    if fail == "identity-diagnostic":
                        host.identity = identity_failure
                    with patch.object(launcher, "approved_scope", return_value=offline_scope(r)):
                        if fail == "identity-diagnostic":
                            with self.assertRaises(ValueError):
                                launcher.Launcher(r, host).run()
                        else:
                            launcher.Launcher(r, host).run()
                    for var, value in contexts:
                        self.assertEqual(var.get(), value)
                finally:
                    for var, token in reversed(tokens):
                        var.reset(token)

    def test_current_closed_authorization_refuses_consumed_wave_without_mutation(self):
        with patch.object(runtime, "APPROVED_POLICY_SHA256", None), \
             patch.object(launcher, "APPROVED_WAVE_ID", None):
            host = Mock(spec=launcher.Host)
            with self.assertRaises(ValueError):
                launcher.Launcher(self.record, host).run()
            for operation in (host.prepare, host.volume, host.create, host.start):
                operation.assert_not_called()

    def test_readiness_diagnostic_operation_and_target_are_strictly_recognized(self):
        token = supervisor.DOCKER_TARGETS.set({"PG": "3"*64})
        stage = supervisor.ADMISSION_STAGE.set("PG_FINAL_READINESS")
        try:
            args = ("exec", "--user", "postgres", "3"*64, "sh", "-c", supervisor.PG_READINESS_PROBE)
            value = supervisor.docker_diagnostic(args, code=1, started=time.monotonic(),
                timeout=5, stdout=b"", stderr=b"cannot connect to the docker daemon SECRET")
            self.assertEqual(value["docker_operation"], "exec_pg_readiness")
            self.assertEqual(value["target_role"], "PG")
            self.assertEqual(value["stderr_class"], "DAEMON_UNAVAILABLE")
            self.assertNotIn("SECRET", json.dumps(value))
            bad = dict(value, docker_operation="secret command")
            self.assertIsNone(supervisor.safe_docker_diagnostic(bad))
        finally:
            supervisor.ADMISSION_STAGE.reset(stage)
            supervisor.DOCKER_TARGETS.reset(token)

    def test_temporary_unix_service_never_enters_control_query(self):
        host = launcher.Host(self.record)
        clock = [0.0]
        def sleep(seconds):
            clock[0] += seconds
        observer = Mock()
        observer.query.side_effect = AssertionError("control query before final service")
        value = dict(State=dict(Running=True, Pid=123, StartedAt="fixed"), RestartCount=0)
        token = supervisor.DOCKER_DEADLINE.set(400)
        try:
            with patch.object(host, "inspect", return_value=value), \
                 patch.object(supervisor, "docker", return_value="WAIT"), \
                 patch.object(supervisor, "LiveObservation", return_value=observer), \
                 patch.object(launcher.time, "monotonic", side_effect=lambda: clock[0]), \
                 patch.object(launcher.time, "sleep", side_effect=sleep):
                with self.assertRaisesRegex(ValueError, "F02_PG_READINESS_TIMEOUT"):
                    host.ready(fixtures.config())
            observer.query.assert_not_called()
        finally:
            supervisor.DOCKER_DEADLINE.reset(token)

    def test_launcher_preserves_primary_safe_code_stage_and_docker_diagnostic(self):
        host = OfflineHost(self.record)
        diagnostic = dict(failure_stage="PG_FINAL_READINESS", docker_operation="other",
            target_role="PG", return_code=1, elapsed_ms=2, timeout_ms=5000,
            stdout_bytes=0, stderr_bytes=20, stderr_sha256="a"*64,
            stderr_class="DAEMON_UNAVAILABLE")
        def ready(config):
            error = ValueError("F02_DOCKER_UNAVAILABLE")
            error.factor02_docker_diagnostic = diagnostic
            raise error
        host.ready = ready
        result = launcher.Launcher(self.record, host).run()
        self.assertEqual(result["error_code"], "F02_DOCKER_UNAVAILABLE")
        self.assertEqual(result["failure_stage"], "PG_FINAL_READINESS")
        self.assertEqual(result["docker_failure"], diagnostic)
        self.assertNotIn("create-APP", host.events)
        self.assertEqual(host.events.count("stop"), 1)


class RootBoundaryTests(unittest.TestCase):
    def run_boundary(self, field=None, changed=None, when="before"):
        # Execute the actual driver's root With subtree through the dispatch call.
        tree = ast.parse(Path(driver.__file__).read_text(encoding="utf-8"))
        node = next(n for n in ast.walk(tree) if isinstance(n, ast.With)
                    and "measure.root_session" in ast.unparse(n.items[0].context_expr))
        body = []
        for statement in node.body:
            body.append(statement)
            if isinstance(statement, ast.With) and "worker.execute" in ast.unparse(statement):
                break
        executable = ast.Module(body=[ast.With(items=node.items, body=body)], type_ignores=[])
        ast.fix_missing_locations(executable)
        with tempfile.TemporaryDirectory() as directory:
            cfg = fixtures.config()
            with patch.object(runtime, "APPROVED_POLICY_SHA256", runtime.policy_identity()):
                expected = runtime.identity_from_config(cfg)
            path = Path(directory)/"lease.json"
            value = dict(expected.values(), state="ADMITTED", observed_epoch=time.time())
            path.write_text(json.dumps(value), encoding="utf-8")
            def change():
                if field == "missing":
                    path.unlink()
                elif field:
                    path.write_text(json.dumps(dict(value, **{field:changed})), encoding="utf-8")
            args = SimpleNamespace(supervisor_lease=path, run_id=fixtures.RUN,
                execution_expected=expected, output=Path(directory)/"arm.json")
            evidence = measurement.Evidence()
            evidence.phase = lambda *a: nullcontext()
            db = Mock()
            db.__enter__ = Mock(side_effect=lambda: (change() if when == "session" else None) or db)
            db.__exit__ = Mock(return_value=False)
            factory = Mock(return_value=db)
            job = SimpleNamespace(id=UUID(fixtures.WAVE), worker_id="offline",
                                  execution_token="offline")
            def create(*a, **k):
                if when == "created":
                    change()
                return job
            create_job = Mock(side_effect=create)
            def claim(*a, **k):
                if when == "claimed":
                    change()
                return job.id
            claim_job, dispatch = Mock(side_effect=claim), Mock()
            cancel = types.ModuleType("app.api.v1.jobs")
            cancel.cancel_job = Mock()
            namespace = dict(measure=evidence, args=args, factory=factory, channel=None,
                nullcontext=nullcontext, create_recalculation_job=create_job,
                claim_next_job=claim_job, execute_claimed_job=dispatch, report={},
                write_new=measurement.write_new, start=None, end=None, datetime=driver.datetime,
                UTC=driver.UTC, monotonic=time.monotonic)
            if when == "before":
                change()
            error = None
            with patch.dict("sys.modules", {"app.api.v1.jobs":cancel}):
                try:
                    exec(compile(executable, "actual-driver-root-boundary", "exec"), namespace)
                except (ValueError, OSError) as exc:
                    error = type(exc).__name__
            if field:
                self.assertIsNotNone(error)
                self.assertEqual(dispatch.call_count, 0)
                self.assertEqual(create_job.call_count, 1 if when in ("created", "claimed") else 0)
                if when in ("created", "claimed"):
                    self.assertEqual(cancel.cancel_job.call_count, 1)
                    proof_path = args.output.with_suffix(".lease-loss.json")
                    proof = json.loads(proof_path.read_text(encoding="utf-8"))
                    self.assertEqual(proof["cleanup"], "RETAINED")
                    self.assertEqual(proof["status"], "FAILED")
            else:
                self.assertIsNone(error)
                self.assertEqual(dispatch.call_count, 1)

    def test_real_driver_root_boundaries_reject_invalid_lease_before_create(self):
        for when in ("before", "session"):
            for key, value in (("state", "REVOKED"), ("observed_epoch", time.time()-11),
                ("harness_sha", "9"*40), ("app_id", "9"*64), ("pg_id", "9"*64),
                ("app_image", "sha256:"+"9"*64), ("pg_image", "sha256:"+"9"*64),
                ("policy_sha256", "9"*64), ("hard_deadline_epoch", time.time()+4400),
                ("missing", None)):
                with self.subTest(when=when, field=key):
                    self.run_boundary(key, value, when)

    def test_created_and_claimed_roots_are_cancel_requested_without_dispatch(self):
        for when in ("created", "claimed"):
            with self.subTest(when=when):
                self.run_boundary("state", "REVOKED", when)

    def test_valid_real_driver_boundary_keeps_business_dispatch(self):
        self.run_boundary()


class Wave03ActivationTests(unittest.TestCase):

    def setUp(self):
        wave = "16e42bfe-b412-4e0b-b6fc-501fefcb8606"
        for module, name, value in (
            (launcher, "APPROVED_WAVE_ID", wave),
            (launcher, "APPROVED_SCOPE_PATH", launcher.APPROVAL_ROOT/(wave+".json")),
            (runtime, "APPROVED_POLICY_SHA256", runtime.policy_identity()),
        ):
            guard = patch.object(module, name, value)
            guard.start()
            self.addCleanup(guard.stop)

    def test_wave03_has_one_new_fixed_uuid4_and_same_reviewed_policy(self):
        self.assertEqual(launcher.APPROVED_WAVE_ID, "16e42bfe-b412-4e0b-b6fc-501fefcb8606")
        self.assertEqual(UUID(launcher.APPROVED_WAVE_ID).version, 4)
        self.assertNotIn(launcher.APPROVED_WAVE_ID, (
            "f129cd9d-a474-42b8-9f35-1e25a6052583", "d12a4e4f-974b-4ba8-8eb1-abb64bc1f743"))
        self.assertEqual(runtime.APPROVED_POLICY_SHA256,
                         "14931b7c4b0012b7387eb8c1b0cccb6801dfd388f5441c32c943af6ea6ca694c")
        self.assertEqual(runtime.require_policy(), runtime.policy_identity())

    def test_wave03_path_is_unique_repo_sibling_not_an_execution_grant(self):
        self.assertEqual(launcher.APPROVED_SCOPE_PATH,
                         launcher.APPROVAL_ROOT/(launcher.APPROVED_WAVE_ID+".json"))
        with patch.object(launcher, "read_record", side_effect=FileNotFoundError), \
             patch.object(Path, "stat", return_value=SimpleNamespace(st_mode=0o444)):
            with self.assertRaises(FileNotFoundError):
                launcher.authorize(dict(wave_id=launcher.APPROVED_WAVE_ID))

    def test_wave03_rejects_both_consumed_waves_and_wrong_identity_before_scope_read(self):
        for wave in ("f129cd9d-a474-42b8-9f35-1e25a6052583",
                     "d12a4e4f-974b-4ba8-8eb1-abb64bc1f743", fixtures.WAVE):
            with self.subTest(wave=wave), patch.object(launcher, "approved_scope") as scope:
                with self.assertRaisesRegex(ValueError, "^F02_WAVE_NOT_AUTHORIZED$"):
                    launcher.authorize(dict(wave_id=wave))
                scope.assert_not_called()

    def test_wave03_missing_deployment_cannot_reach_host_mutations(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory)/"not-approved.json"
            host = Mock(spec=launcher.Host)
            with patch.object(launcher, "APPROVED_SCOPE_PATH", missing):
                with self.assertRaises(FileNotFoundError):
                    launcher.Launcher(dict(wave_id=launcher.APPROVED_WAVE_ID), host).run()
            self.assertFalse(missing.exists())
            for method in (host.identity, host.prepare, host.volume, host.create, host.start,
                           host.persist):
                method.assert_not_called()

    def test_wave03_keeps_91acc701_closed_historical_authority(self):
        for module, names in ((runtime, ("APPROVED_POLICY_SHA256",)),
                              (launcher, ("APPROVED_WAVE_ID", "APPROVED_SCOPE_PATH"))):
            raw = subprocess.check_output(["git", "show",
                "91acc701273c9cb6b32bd078263ca7a2857ba8ea:scripts/"+
                Path(module.__file__).name], timeout=5)
            values = {n.targets[0].id: ast.literal_eval(n.value) for n in ast.parse(raw).body
                      if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                      and n.targets[0].id in names}
            self.assertEqual(values, dict.fromkeys(names))

    def test_wave03_v12_never_grants_execution_and_preserves_v11_history(self):
        from scripts import factor02_cpd_admission as admission

        v11 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v11.json")
                         .read_text(encoding="utf-8"))
        v12 = json.loads(Path("docs/acceptance/factor02_measurement_sources_v12.json")
                         .read_text(encoding="utf-8"))
        self.assertEqual(v12["historical_contracts"], dict(v11["historical_contracts"],
                         v11="91acc701273c9cb6b32bd078263ca7a2857ba8ea"))
        self.assertEqual(v12["schema"], "factor02.measurement-sources.v12")
        self.assertEqual(v12["sources"], admission.HISTORICAL_V12_PINNED_SOURCES)
        self.assertIs(v12["execution_authorized"], False)
        self.assertEqual(v12["purpose"], "OFFLINE_INTEGRITY_ONLY")
        self.assertEqual(v12["prepared_against_commit"],
                         "91acc701273c9cb6b32bd078263ca7a2857ba8ea")
        self.assertIsNone(admission.APPROVED_IMAGE_ALLOWLIST)
        for name, digest in v12["sources"].items():
            self.assertEqual(hashlib.sha256(subprocess.check_output(["git", "show",
                "24b8bdc76b9c1bc02b02ecfaa89b0c917a4bb6e0:"+name], timeout=5)
                .replace(b"\r\n", b"\n"))
                             .hexdigest(), digest)


if __name__ == "__main__":
    unittest.main()
