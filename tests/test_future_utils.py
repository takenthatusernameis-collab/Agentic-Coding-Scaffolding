"""Tests for future_utils."""

import __future__ as _future

import unittest

import future_utils
from future_utils import (
    CO_FUTURE_ABSOLUTE_IMPORT,
    CO_FUTURE_ANNOTATIONS,
    CO_FUTURE_BARRY_AS_BDFL,
    CO_FUTURE_DIVISION,
    CO_FUTURE_GENERATOR_STOP,
    CO_FUTURE_PRINT_FUNCTION,
    CO_FUTURE_UNICODE_LITERALS,
    CO_FUTURE_WITH_STATEMENT,
    CO_GENERATOR_ALLOWED,
    CO_NESTED,
    FutureFeature,
    all_features,
    compiler_flag,
    compiler_flags,
    enabled_features,
    feature_names,
    get_feature,
    has_feature,
    is_mandatory,
    mandatory_release,
    optional_release,
)


class TestFutureUtils(unittest.TestCase):
    def test_feature_names_match_stdlib(self):
        self.assertEqual(feature_names(), sorted(_future.all_feature_names))
        self.assertIn("annotations", feature_names())

    def test_get_feature_matches_stdlib(self):
        for name in _future.all_feature_names:
            with self.subTest(name=name):
                stdlib_feature = getattr(_future, name)
                record = get_feature(name)
                self.assertIsInstance(record, FutureFeature)
                self.assertEqual(record.name, name)
                self.assertEqual(record.compiler_flag, stdlib_feature.compiler_flag)
                self.assertEqual(record.optional_release, stdlib_feature.getOptionalRelease())
                self.assertEqual(record.mandatory_release, stdlib_feature.getMandatoryRelease())

    def test_get_feature_is_case_insensitive_and_strips_whitespace(self):
        self.assertEqual(get_feature("ANNOTATIONS").name, "annotations")
        self.assertEqual(get_feature("  Annotations\t").name, "annotations")
        self.assertEqual(get_feature("Barry_As_Flufl").name, "barry_as_FLUFL")

    def test_get_feature_type_errors(self):
        for bad in (1, None, True, b"annotations", ["annotations"]):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    get_feature(bad)

    def test_get_feature_value_errors(self):
        for bad in ("", "   ", "not_a_feature"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    get_feature(bad)

    def test_all_features(self):
        features = all_features()
        self.assertEqual(len(features), len(feature_names()))
        self.assertEqual([feature.name for feature in features], feature_names())
        self.assertTrue(all(isinstance(feature, FutureFeature) for feature in features))
        self.assertEqual(features, [get_feature(name) for name in feature_names()])

    def test_future_feature_record(self):
        record = FutureFeature(
            name="annotations",
            compiler_flag=CO_FUTURE_ANNOTATIONS,
            optional_release=(3, 7, 0, "beta", 1),
            mandatory_release=None,
        )
        self.assertEqual(record._asdict()["name"], "annotations")
        self.assertIsNone(record.mandatory_release)
        self.assertEqual(get_feature("annotations"), get_feature("annotations"))

    def test_has_feature(self):
        self.assertTrue(has_feature("annotations"))
        self.assertTrue(has_feature("BARRY_AS_FLUFL"))
        self.assertFalse(has_feature("not_a_feature"))
        self.assertFalse(has_feature(""))
        self.assertFalse(has_feature("   "))

    def test_has_feature_type_errors(self):
        for bad in (1, None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    has_feature(bad)

    def test_compiler_flag(self):
        for name in feature_names():
            with self.subTest(name=name):
                self.assertEqual(compiler_flag(name), getattr(_future, name).compiler_flag)
        self.assertEqual(compiler_flag("annotations"), CO_FUTURE_ANNOTATIONS)

    def test_compiler_flag_errors(self):
        with self.assertRaises(TypeError):
            compiler_flag(1)
        with self.assertRaises(ValueError):
            compiler_flag("")
        with self.assertRaises(ValueError):
            compiler_flag("nope")

    def test_compiler_flags(self):
        self.assertEqual(compiler_flags([]), 0)
        self.assertEqual(compiler_flags(["annotations"]), compiler_flag("annotations"))
        expected = compiler_flag("annotations") | compiler_flag("division")
        self.assertEqual(compiler_flags(["annotations", "division"]), expected)
        self.assertEqual(compiler_flags(("division", "annotations")), expected)
        self.assertEqual(compiler_flags({"annotations", "division"}), expected)
        self.assertEqual(compiler_flags(iter(["annotations"])), compiler_flag("annotations"))
        self.assertEqual(
            compiler_flags(["annotations", "annotations"]), compiler_flag("annotations")
        )

    def test_compiler_flags_type_errors(self):
        with self.assertRaises(TypeError):
            compiler_flags("annotations")
        with self.assertRaises(TypeError):
            compiler_flags(b"annotations")
        with self.assertRaises(TypeError):
            compiler_flags(1)
        with self.assertRaises(TypeError):
            compiler_flags([1])
        with self.assertRaises(TypeError):
            compiler_flags([None])

    def test_compiler_flags_value_errors(self):
        with self.assertRaises(ValueError):
            compiler_flags([""])
        with self.assertRaises(ValueError):
            compiler_flags(["annotations", "nope"])

    def test_enabled_features(self):
        self.assertEqual(enabled_features(0), [])
        self.assertEqual(enabled_features(compiler_flag("annotations")), ["annotations"])
        self.assertEqual(
            enabled_features(compiler_flags(["division", "annotations"])),
            ["annotations", "division"],
        )
        # CO_NESTED is the compiler flag of the nested_scopes feature.
        self.assertEqual(enabled_features(CO_NESTED), ["nested_scopes"])
        # Unrelated code-object bits do not enable any feature.
        self.assertEqual(enabled_features(CO_GENERATOR_ALLOWED), [])

    def test_enabled_features_from_compiled_code(self):
        code = compile(
            "def f(x: int) -> int:\n    return x\n",
            "<future_utils-test>",
            "exec",
            flags=compiler_flag("annotations"),
        )
        self.assertTrue(code.co_flags & CO_FUTURE_ANNOTATIONS)
        self.assertIn("annotations", enabled_features(code.co_flags))

    def test_enabled_features_errors(self):
        for bad in ("1", 1.0, None, True):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    enabled_features(bad)
        with self.assertRaises(ValueError):
            enabled_features(-1)

    def test_optional_and_mandatory_release(self):
        self.assertEqual(optional_release("annotations"), (3, 7, 0, "beta", 1))
        self.assertIsNone(mandatory_release("annotations"))
        for name in feature_names():
            with self.subTest(name=name):
                stdlib_feature = getattr(_future, name)
                self.assertEqual(optional_release(name), stdlib_feature.getOptionalRelease())
                self.assertEqual(mandatory_release(name), stdlib_feature.getMandatoryRelease())

    def test_optional_and_mandatory_release_errors(self):
        with self.assertRaises(TypeError):
            optional_release(None)
        with self.assertRaises(ValueError):
            optional_release("")
        with self.assertRaises(TypeError):
            mandatory_release(2)
        with self.assertRaises(ValueError):
            mandatory_release("nope")

    def test_is_mandatory(self):
        self.assertTrue(is_mandatory("nested_scopes"))
        self.assertFalse(is_mandatory("annotations"))
        self.assertFalse(is_mandatory("barry_as_FLUFL"))
        with self.assertRaises(TypeError):
            is_mandatory(1)
        with self.assertRaises(ValueError):
            is_mandatory("nope")

    def test_code_object_constants_match_stdlib(self):
        self.assertEqual(CO_NESTED, _future.CO_NESTED)
        self.assertEqual(CO_GENERATOR_ALLOWED, _future.CO_GENERATOR_ALLOWED)
        self.assertEqual(CO_FUTURE_ABSOLUTE_IMPORT, compiler_flag("absolute_import"))
        self.assertEqual(CO_FUTURE_ANNOTATIONS, compiler_flag("annotations"))
        self.assertEqual(CO_FUTURE_BARRY_AS_BDFL, compiler_flag("barry_as_FLUFL"))
        self.assertEqual(CO_FUTURE_DIVISION, compiler_flag("division"))
        self.assertEqual(CO_FUTURE_GENERATOR_STOP, compiler_flag("generator_stop"))
        self.assertEqual(CO_FUTURE_PRINT_FUNCTION, compiler_flag("print_function"))
        self.assertEqual(CO_FUTURE_UNICODE_LITERALS, compiler_flag("unicode_literals"))
        self.assertEqual(CO_FUTURE_WITH_STATEMENT, compiler_flag("with_statement"))

    def test_every_export_exists(self):
        for name in future_utils.__all__:
            with self.subTest(name=name):
                self.assertTrue(hasattr(future_utils, name), name)


if __name__ == "__main__":
    unittest.main()
