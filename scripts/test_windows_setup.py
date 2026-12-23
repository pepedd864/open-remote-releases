"""Offline checks for the installer contract. ISCC and SCM still need Windows."""
from pathlib import Path
import hashlib
import re
import unittest

SCRIPT = Path(__file__).with_name("open-remote.iss").read_text(encoding="utf-8-sig")
SECTIONS = dict(re.findall(r"^\[(\w+)\]\n(.*?)(?=^\[|\Z)", SCRIPT, re.M | re.S))


class WindowsSetup(unittest.TestCase):
    def test_scope(self):
        setup = dict(line.split("=", 1) for line in SECTIONS["Setup"].splitlines() if "=" in line)
        self.assertEqual(setup["AppId"], "org.openremote.app")
        self.assertEqual(setup["PrivilegesRequired"], "admin")
        self.assertEqual(setup["PrivilegesRequiredOverridesAllowed"], "commandline")
        self.assertEqual(setup["DefaultDirName"], r"{autopf}\OpenRemote")
        self.assertEqual(setup["UsePreviousTasks"], "yes")
        self.assertEqual(setup["RestartApplications"], "no")
        self.assertIn("runasoriginaluser", SECTIONS["Run"])
        self.assertIn("service launch", SECTIONS["Run"])
        self.assertNotRegex(SCRIPT.lower(), "vdd-|microphone-|appdata|uninstalldelete")

    def test_vendored_translation(self):
        script = Path(__file__).parent
        contents = (script / "ChineseSimplified.isl").read_bytes()
        self.assertEqual(hashlib.sha256(contents).hexdigest(),
                         "dceca9fea16ea057a64012ac8744a1eca7dc6ce3187d0c8991accbb539f2d4a0")
        self.assertIn('Name: "chinesesimp"; MessagesFile: "ChineseSimplified.isl"', SECTIONS["Languages"])
        self.assertIn("LanguageID=$0804", contents.decode("utf-8-sig"))
        self.assertIn(hashlib.sha256(contents).hexdigest(), (script / "package-windows.ps1").read_text())

    def test_choice(self):
        task = SECTIONS["Tasks"].strip()
        self.assertEqual(len(task.splitlines()), 1)
        self.assertIn('Name: "systemhelper"', task)
        self.assertIn("Check: IsAdminInstallMode", task)
        self.assertNotIn("unchecked", task)
        self.assertIn("安装系统助手（推荐）", SCRIPT)
        self.assertIn("远控时可以看到并操作锁屏、登录界面和管理员权限弹窗", SCRIPT)
        for key in re.findall(r"\{cm:(\w+)\}|(?:Warn|CustomMessage)\('([A-Za-z]+)'\)", SCRIPT):
            for lang in ("english", "chinesesimp"):
                self.assertIn(lang + "." + "".join(key) + "=", SECTIONS["CustomMessages"])

    def test_lifecycle(self):
        self.assertIn('DestName: "OpenRemoteUpdate.exe"', SECTIONS["Files"])
        self.assertIn('DestName: "setup-helper.exe"', SECTIONS["Files"])
        code = SECTIONS["Code"]
        sequence = ["PrepareToInstall", "if not IsAdminInstallMode then Exit", "check-setup",
                    "stop-setup", "ssPostInstall", "WizardIsTaskSelected('systemhelper')",
                    "RunHelper(Worker, 'install')", "Warn('HelperFailed')",
                    "ExecAsOriginalUser(Worker, 'service migrate-user'", "resume-safe",
                    "usUninstall", "uninstall-owned"]
        offsets = [code.index(token) for token in sequence]
        self.assertEqual(offsets, sorted(offsets))
        self.assertNotIn("RegQueryStringValue", code)


if __name__ == "__main__":
    unittest.main()
