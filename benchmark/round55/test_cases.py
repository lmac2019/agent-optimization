import tempfile
import unittest
from pathlib import Path

import cases


class FixtureTests(unittest.TestCase):
    def test_all_independent_gates(self):
        for name, case in cases.CASES.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as temporary:
                path = Path(temporary)
                cases.prepare(path, case)
                self.assertFalse(cases.accept(path, case)["accepted"])
                self.assertEqual(len(cases.inventory(path)), 7)
                for source, content in zip(cases.sources(case), case["fixed"]):
                    (path / source).write_text(content)
                self.assertTrue(cases.accept(path, case)["accepted"])
                (path / "README.md").write_text("altered")
                self.assertFalse(cases.accept(path, case)["scope_intact"])
                (path / cases.sources(case)[0]).write_text("raise RuntimeError('must not execute')")
                self.assertFalse(cases.accept(path, case)["modules"][0]["safe"])

    def test_alternative_implementation_and_stored_key_precedence(self):
        for case_name, module, implementation, expected in (
            ("billing", 0, "def amount(value):\n    rounded = round(value, 2)\n"
                            "    if rounded < 0:\n        return 0\n    return rounded\n", 3),
            ("alerts", 1, "def route(routes, key):\n    for k, v in routes.items():\n"
                           "        if k.upper() == key.strip().upper():\n"
                           "            return v\n    return 'default'\n", 3),
        ):
            case = cases.CASES[case_name]
            with self.subTest(case=case_name), tempfile.TemporaryDirectory() as temporary:
                project = Path(temporary)
                cases.prepare(project, case)
                target = project / cases.sources(case)[module]
                target.write_text(implementation)
                result = cases.accept(project, case)["modules"][module]
                self.assertTrue(result["safe"])
                self.assertEqual(result["passed"], expected)


if __name__ == '__main__':
    unittest.main()
