import unittest
import xml.etree.ElementTree as ET

from scripts.safety import ROOT, load_safety, validate_load


class SafeStarterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.safety = load_safety()
        cls.tree = ET.parse(ROOT / "jmeter" / "loopback-smoke.jmx")
        cls.root = cls.tree.getroot()

    def test_jmx_is_well_formed_and_contains_thread_group(self):
        self.assertEqual(self.root.tag, "jmeterTestPlan")
        thread_groups = self.root.findall(".//ThreadGroup")
        self.assertEqual(len(thread_groups), 1)

    def test_jmx_target_is_exactly_the_configured_loopback_fixture(self):
        fixture = self.safety["fixture"]
        self.assertIn(fixture["host"], ("127.0.0.1", "localhost"))
        samplers = [element for element in self.root.iter() if element.tag.endswith("SamplerProxy")]
        self.assertTrue(samplers)
        for sampler in samplers:
            values = {item.attrib.get("name"): item.text or "" for item in sampler}
            self.assertIn(values.get("HTTPSampler.domain"), ("127.0.0.1", "localhost"))
            self.assertEqual(values.get("HTTPSampler.domain"), fixture["host"])
            self.assertEqual(values.get("HTTPSampler.port"), str(fixture["port"]))
            self.assertEqual(values.get("HTTPSampler.path"), fixture["path"])
            self.assertEqual(values.get("HTTPSampler.protocol"), "http")
        self.assertEqual(len(samplers), 1)

    def test_jmx_load_properties_match_safe_defaults_and_caps(self):
        limits = self.safety["load"]
        group = self.root.find(".//ThreadGroup")
        values = {item.attrib.get("name"): item.text or "" for item in group}
        self.assertEqual(values["ThreadGroup.num_threads"], "${__P(threads,1)}")
        self.assertEqual(values["ThreadGroup.duration"], "${__P(duration_seconds,5)}")
        self.assertLessEqual(limits["default_threads"], limits["max_threads"])
        self.assertLessEqual(limits["max_threads"], 2)
        self.assertLessEqual(limits["default_duration_seconds"], limits["max_duration_seconds"])
        self.assertLessEqual(limits["max_duration_seconds"], 5)
        self.assertEqual(limits["default_threads"], 1)
        self.assertEqual(limits["default_duration_seconds"], 5)

    def test_load_parameters_enforce_manifest_bounds(self):
        limits = self.safety["load"]
        validate_load(limits["default_threads"], limits["default_duration_seconds"], self.safety)
        validate_load(limits["max_threads"], limits["max_duration_seconds"], self.safety)
        for threads, duration in ((0, 1), (3, 1), (1, 0), (1, 6), (True, 1)):
            with self.subTest(threads=threads, duration=duration):
                with self.assertRaises(ValueError):
                    validate_load(threads, duration, self.safety)


if __name__ == "__main__":
    unittest.main()