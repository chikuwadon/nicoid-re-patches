"""Harden the existing login WebView without changing its cookie or JS flow."""
from pathlib import Path
import re


POLICY = 'Le/e/a/WebViewSecurityPolicy;->apply(Landroid/webkit/WebView;)V'


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Expected one login WebView insertion point')
    return text.replace(old, new, 1)


def apply(root):
    path = root / 'helpers.mpe.src/e/e/a/LoginSupport.smali'
    text = path.read_text()
    start = '.method public static loadLogin(Landroid/webkit/WebView;Ljava/lang/String;)V'
    begin = text.index(start)
    end = text.index('.end method', begin)
    method = text[begin:end]
    if POLICY in method:
        raise ValueError('Login WebView policy already applied')
    register_line = re.search(r'(?m)^    \.(?:locals|registers) \d+$', method)
    if register_line is None:
        raise ValueError('Unexpected LoginSupport.loadLogin registers')
    insert = register_line.end()
    method = method[:insert] + '\n    invoke-static {p0}, ' + POLICY + method[insert:]
    text = text[:begin] + method + text[end:]
    if text.count(POLICY) != 1:
        raise ValueError('Login WebView policy call count changed')
    path.write_text(text)


def allow_audited_classes(raw):
    anchor = '  "Le/e/a/SettingsValueStyle246;",'
    line = '  "Le/e/a/WebViewSecurityPolicy;",\n'
    if line in raw:
        raise ValueError('WebView security policy already audited')
    return once(raw, anchor, line + anchor)


def expected_classes():
    return {Path('e/e/a/WebViewSecurityPolicy.smali')}
