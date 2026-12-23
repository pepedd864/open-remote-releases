"""Check the Mac runner race offline."""
import unittest

from package_offline import MAC, choose
from publish_release import PACKAGES


def jobs(mac=None, **changes):
    return {**{target: "success" for target in PACKAGES}, MAC: mac,
            **{key.replace("_", "-"): value for key, value in changes.items()}}


class ChooseTest(unittest.TestCase):
    def test_takes_the_first_mac_build(self):
        self.assertEqual(choose(jobs("success"), jobs(None)), ("full", True))
        self.assertEqual(choose(jobs(None), jobs("success")), ("spare", True))

    def test_waits_for_the_other_packages(self):
        self.assertEqual(choose(jobs("success", windows_x64=None), jobs(None)), ("full", False))
        self.assertEqual(choose(jobs(None, windows_x64=None), jobs("success")), ("spare", False))
        self.assertEqual(choose(jobs(None), jobs(None)), (None, False))

    def test_survives_one_mac_failure(self):
        self.assertEqual(choose(jobs("cancelled"), jobs(None)), (None, False))
        self.assertEqual(choose(jobs("cancelled"), jobs("success")), ("spare", True))
        self.assertEqual(choose(jobs(None), jobs("failure")), (None, False))
        self.assertEqual(choose(jobs("success"), jobs("failure")), ("full", True))

    def test_stops_on_failure(self):
        with self.assertRaisesRegex(SystemExit, "Both Mac builds failed"):
            choose(jobs("cancelled"), jobs("failure"))
        with self.assertRaisesRegex(SystemExit, "windows-x64"):
            choose(jobs("success", windows_x64="failure"), jobs(None))

    def test_ignores_other_targets_of_the_spare_run(self):
        self.assertEqual(choose(jobs(None), {target: "missing" for target in PACKAGES} | {MAC: "success"}),
                         ("spare", True))


if __name__ == "__main__":
    unittest.main()
