from pathlib import Path
import tempfile
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import login_security


class LoginSecurityWiringTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.target = self.root / 'helpers.mpe.src/e/e/a/LoginSupport.smali'
        self.target.parent.mkdir(parents=True)

    def tearDown(self):
        self.temp.cleanup()

    def test_inserts_once_before_existing_cookie_and_navigation_logic(self):
        self.target.write_text('''.method public static loadLogin(Landroid/webkit/WebView;Ljava/lang/String;)V
    .registers 5
    invoke-virtual {p0}, Landroid/webkit/WebView;->getContext()Landroid/content/Context;
    invoke-virtual {p0, p1}, Landroid/webkit/WebView;->loadUrl(Ljava/lang/String;)V
.end method
''')
        login_security.apply(self.root)
        text = self.target.read_text()
        self.assertEqual(text.count(login_security.POLICY), 1)
        self.assertLess(text.index(login_security.POLICY), text.index('->getContext('))
        self.assertLess(text.index(login_security.POLICY), text.index('->loadUrl('))
        with self.assertRaisesRegex(ValueError, 'already applied'):
            login_security.apply(self.root)

    def test_rejects_ambiguous_or_unexpected_insertion_points(self):
        self.target.write_text('''.method public static loadLogin(Landroid/webkit/WebView;Ljava/lang/String;)V
    invoke-virtual {p0, p1}, Landroid/webkit/WebView;->loadUrl(Ljava/lang/String;)V
.end method
''')
        with self.assertRaisesRegex(ValueError, 'registers'):
            login_security.apply(self.root)

    def test_supports_locals_register_directive(self):
        self.target.write_text('''.method public static loadLogin(Landroid/webkit/WebView;Ljava/lang/String;)V
    .locals 2
    invoke-virtual {p0, p1}, Landroid/webkit/WebView;->loadUrl(Ljava/lang/String;)V
.end method
''')
        login_security.apply(self.root)
        text = self.target.read_text()
        self.assertEqual(text.count(login_security.POLICY), 1)
        self.assertIn('    .locals 2\n    invoke-static {p0},', text)

    def test_extends_exact_audited_class_inventory_once(self):
        source = '  "Le/e/a/SettingsValueStyle246;",\n'
        changed = login_security.allow_audited_classes(source)
        self.assertEqual(changed.count('Le/e/a/WebViewSecurityPolicy;'), 1)
        with self.assertRaisesRegex(ValueError, 'already audited'):
            login_security.allow_audited_classes(changed)


if __name__ == '__main__':
    unittest.main()
