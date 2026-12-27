#!/usr/bin/env python3
"""Read-only interoperability gate: identical MPP, verified official Desktop/Patcher hosts.

Test pins describe CI inputs only, never runtime eligibility. No uploads, APK download,
secret, public artifact/cache or release operation. All private outputs remain local.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIXTURE = HERE.parent / 'fixture/run.py'
STOCK = '17fc6b46228af184437ade7e6f5573915bc655b86996307ff3270fdf35279cce'
DESK = 'MorpheApp/morphe-desktop'
PATCH = 'MorpheApp/morphe-patcher'
APP = 'chikuwadon/nicoid-re-patches'
VERSION = r'(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-[0-9A-Za-z]+(?:\.[0-9A-Za-z]+)*)?'
PINS = json.loads((HERE / 'hosts.json').read_text())
PIN_STABLE = '2.9.1'
HASH = r'[0-9a-f]{64}'
CURL = ['curl', '--disable', '--fail', '--silent', '--show-error', '--location',
        '--proto', '=https', '--proto-redir', '=https', '--max-redirs', '5',
        '--retry', '2', '--connect-timeout', '10', '--max-time', '100']


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def version(text):
    require(isinstance(text, str) and re.fullmatch(VERSION, text), 'unsupported version syntax')
    return text


def digest(text):
    require(isinstance(text, str) and re.fullmatch(HASH, text), 'missing trusted SHA-256')
    return text


def metadata(repo, suffix):
    # Fixed org/repository/endpoint only. No API token reaches the runtime or redirects.
    require(repo in (DESK, PATCH, APP) and suffix in ('latest', '?per_page=100'), 'invalid endpoint')
    url = f'https://api.github.com/repos/{repo}/releases' + ('/latest' if suffix == 'latest' else suffix)
    return json.loads(subprocess.check_output(CURL + ['--max-filesize', '4194304', url], timeout=320))


def channels(repo, releases=None):
    stable = metadata(repo, 'latest')
    require(not stable['draft'] and not stable['prerelease'], 'unpublished/stale stable')
    # GitHub sorts by creation time, not semantic version. Select the most recently
    # published preview that is ahead of stable; historical prereleases are not a head.
    sv = version(stable['tag_name'].removeprefix('v'))
    require('-' not in sv, 'stable channel points to a prerelease')
    def base(v): return tuple(map(int, v.partition('-')[0].split('.')))
    previews = [r for r in (metadata(repo, '?per_page=100') if releases is None else releases)
                if not r['draft'] and r['prerelease'] and r.get('published_at') and
                base(version(r['tag_name'].removeprefix('v'))) > base(sv)]
    return [stable] + ([max(previews, key=lambda r: r['published_at'])] if previews else [])



def current_targets():
    """Current stable, previous published stable, and active preview; no legacy whitelist."""
    rows = metadata(PATCH, '?per_page=100')
    active = [version(r['tag_name'].removeprefix('v')) for r in channels(PATCH, rows)]
    stable = active[0]
    key = lambda v: tuple(map(int, v.split('.')))
    previous = []
    for row in rows:
        if row['draft'] or row['prerelease'] or not row.get('published_at'):
            continue
        v = version(row['tag_name'].removeprefix('v'))
        if '-' not in v and key(v) < key(stable):
            previous.append(v)
    require(previous, 'UNTESTED: previous official stable release not resolved')
    return list(dict.fromkeys([stable, max(previous, key=key), *active[1:]]))

def targets_for(mode):
    if mode=='baseline': return [PIN_STABLE]
    current=current_targets()
    return list(dict.fromkeys([*PINS,*current])) if mode=='full' else current

def asset(release, repo, name):
    v = version(release['tag_name'].removeprefix('v'))
    url = f'https://github.com/{repo}/releases/download/v{v}/{name}'
    rows = [x for x in release['assets'] if x['name'] == name and x['state'] == 'uploaded']
    require(len(rows) == 1 and rows[0]['browser_download_url'] == url, 'missing or unexpected official asset')
    d = rows[0].get('digest', '')
    require(isinstance(d, str) and d.startswith('sha256:'), 'no upstream release asset SHA-256')
    return url, digest(d[7:])


def fetch(cache, name, url, pin, limit):
    digest(pin)
    require('/' not in name and not name.startswith('.'), 'invalid cache file')
    target = cache / name
    if target.exists():
        require(sha(target) == pin, f'cache digest mismatch: {name}')
        return target
    with tempfile.NamedTemporaryFile(dir=cache, delete=False) as tmp:
        path = Path(tmp.name)
    try:
        subprocess.run(CURL + ['--max-filesize', str(limit), '-o', str(path), url], check=True, timeout=320)
        require(0 < path.stat().st_size <= limit and sha(path) == pin, f'unverified asset: {name}')
        os.replace(path, target)
    finally:
        path.unlink(missing_ok=True)
    return target


def host_version(path):
    with ZipFile(path) as z:
        member = 'app/morphe/patcher/version.properties'
        require(z.namelist().count(member) == 1 and z.getinfo(member).file_size < 4096, 'ambiguous engine metadata')
        m = re.findall(r'^version=([^\r\n]+)$', z.read(member).decode().replace('\r\n', '\n'), re.M)
        require(len(m) == 1, 'ambiguous embedded engine version')
        return version(m[0])


def manifest(mpp):
    with ZipFile(mpp) as z:
        member = 'META-INF/MANIFEST.MF'
        require(z.namelist().count(member) == 1 and z.getinfo(member).file_size < 16384, 'ambiguous MPP manifest')
        lines = z.read(member).decode().splitlines()
    def field(name):
        matches = [line[len(name)+2:] for line in lines if line.startswith(name + ': ')]
        require(len(matches) == 1, f'invalid {name}')
        return version(matches[0])
    return field('Version'), field('Patcher-Version')


def pinned(cache, target):
    desktop, pin = PINS[target]
    version(desktop)
    name = f'morphe-desktop-{desktop}-all.jar'
    path = fetch(cache, name, f'https://github.com/{DESK}/releases/download/v{desktop}/{name}', pin, 150 << 20)
    require(host_version(path) == target, 'pinned Desktop does not embed requested Patcher')
    return path


def hosts(cache, targets):
    out = {v: pinned(cache, v) for v in targets if v in PINS}
    if set(targets) - out.keys():
        # Desktop and Patcher versions do not advance together. A previous Patcher stable
        # may require a historical official Desktop jar even when both active channels exist.
        rows=metadata(DESK, '?per_page=100')
        active=channels(DESK, rows)
        historical=sorted((r for r in rows if not r['draft'] and r.get('published_at')),
                          key=lambda r:r['published_at'],reverse=True)
        if all('-' not in v for v in set(targets)-out.keys()):
            historical.sort(key=lambda r:bool(r['prerelease']))  # keep newest first within each channel
        seen={v[0] for v in PINS.values()}
        extra=0
        for rel in active+historical:
            d = version(rel['tag_name'].removeprefix('v'))
            if d in seen: continue
            seen.add(d)
            name=f'morphe-desktop-{d}-all.jar'
            if rel not in active:
                if extra>=3: break  # bounded cost; uncovered engine remains explicitly UNTESTED
                if not any(a.get('name')==name for a in rel.get('assets',())): continue
                extra+=1
            url,pin=asset(rel,DESK,name)
            path=fetch(cache,name,url,pin,150 << 20)
            actual=host_version(path)
            if actual in targets:
                out.setdefault(actual,path)
            if not set(targets)-out.keys(): break
    missing = set(targets) - out.keys()
    require(not missing, f'UNTESTED: upstream Patcher lacks matching verified Desktop host: {sorted(missing)}. Provision matching official runtime; do not substitute an older version.')
    return out


def run_host(mpp, stock, runtime, work, prepared, ecj, engine, profile_case=False):
    app, behavior = manifest(mpp)
    classes = work / 'loader'; classes.mkdir()
    cp = str(runtime)
    compiler = ['java', '-jar', str(ecj), '-8'] if ecj else ['javac']
    def javac(src, output, **kwargs):
        return subprocess.run(compiler + ['-proc:none', '-cp', cp, '-d', str(output), str(src)], **kwargs)
    javac(HERE/'LoadMPP.java', classes, check=True)
    subprocess.run(['java', '-cp', os.pathsep.join(map(str, (classes, runtime))),
                    'LoadMPP', str(mpp), app, behavior], check=True)
    fixture = [sys.executable, '-B', str(FIXTURE), '--runtime', cp, '--work', str(work/'fixture')]
    if engine in PINS:  # prior observations, not a capability rule for future hosts
        fixture += ['--expect', 'legacy' if engine in ('2.5.0', '2.8.2') else 'modern']
    if prepared: fixture += ['--prepared', str(prepared)]
    if ecj: fixture += ['--ecj', str(ecj)]
    fixture_log = subprocess.run(fixture, check=True, text=True, stdout=subprocess.PIPE).stdout
    print(fixture_log, end=''); trace = json.loads(fixture_log.splitlines()[-1])
    result = {'mpp_load': 'pass', 'fixture': 'pass', 'observed_fixture_route': trace['route'],
              'stock_apply': 'not run: no private stock supplied'}
    if profile_case and trace['route'] == 'modern':
        # The real stock has no baseline profile; test valid rebasing and malformed stripping
        # separately with the *same* tiny public-API removal/extension fixture.
        subprocess.run([sys.executable, '-B', str(FIXTURE.parent/'profile.py'), '--runtime', cp,
                        '--prepared', str(prepared or work/'fixture'), '--work', str(work/'profile')], check=True)
        result['art_profile_fixture'] = 'pass'
    if stock is not None:
        # Use the actual host's default PatcherConfig; old constructor overloads
        # can compile on multiple releases but enforce different engine modes.
        # Never retry an apply after the Patcher begins mutating its workspace.
        cls = work/'apply-host'; cls.mkdir()
        javac(FIXTURE.parent/'Host.java', cls, check=True)
        apk = work/'applied.apk'
        subprocess.run(['java', '-Xmx1200m', '-XX:+UseSerialGC', '-cp', os.pathsep.join(map(str, (cls, runtime))),
                        'Host', str(mpp), str(stock), str(work/'engine-work'), str(apk), 'nicoid Re'],
                       check=True, timeout=300)
        with ZipFile(apk) as z: require(z.testzip() is None, 'applied APK contains corrupt ZIP entry')
        inv = runpy.run_path(str(ROOT/'porting/revisions/v2.4.2-dev.4/verify_rebuild.py'))['inventory']
        inv(apk)  # complete output has manifest/ARSC, required classes and no duplicated definitions
        result.update(stock_apply='pass', applied_sha256=sha(apk))
    return result


def witnessed(witness, mpp_digest, targets):
    if not witness.is_file():
        return False
    record = json.loads(witness.read_text())
    return (record.get('mpp_sha256') == mpp_digest and record.get('stock_sha256') == STOCK and
            set(targets) <= record.get('hosts', {}).keys() and
            all(v in PINS and record['hosts'][v].get('host_jar_sha256') == PINS[v][1] and
                re.fullmatch(HASH, record['hosts'][v].get('applied_sha256', '')) and
                record['hosts'][v].get('stock_apply') == 'pass' for v in targets))


def main(args):
    cache = args.cache.resolve(); cache.mkdir(parents=True, exist_ok=True)
    work = args.work.resolve(); work.mkdir(parents=True, exist_ok=False)
    stock = args.stock.resolve() if args.stock else None
    if stock: require(sha(stock) == STOCK, 'stock must be original nicoid 6.49')
    if args.mode == 'watch':
        targets = [version(x['tag_name'].removeprefix('v')) for x in channels(PATCH)]
        release = metadata(APP, 'latest')
        require(not release['draft'] and not release['prerelease'], 'MPP must be public stable')
        app = version(release['tag_name'].removeprefix('v')); name = f'patches-{app}.mpp'
        url, pin = asset(release, APP, name)
        if not args.force and not stock and witnessed(HERE/'public-witness.json', pin, targets):
            print('UNCHANGED: exact published MPP + stable/preview covered by reviewed private stock evidence; no binaries downloaded')
            return
        mpp = fetch(cache, name, url, pin, 48 << 20)
    else:
        require(args.mpp is not None and args.sha256 is not None, 'expected exact same MPP + SHA')
        mpp, pin = args.mpp.resolve(), digest(args.sha256)
        targets=targets_for(args.mode)
    require(sha(mpp) == pin, 'MPP identity mismatch')
    targets = list(dict.fromkeys(targets))
    if args.mode == 'full': require(manifest(mpp)[1] in targets, 'MPP behavior target untested by matrix')
    matrix = hosts(cache, targets)
    report = {'mpp_sha256': pin, 'mode': args.mode, 'hosts': {}}
    # Compile the tiny fixture once on the current stable host, then reuse its
    # exact input bytes. The actual MPP is already one identical hash across all rows.
    prepared = None
    profile_targets = ({PIN_STABLE, '2.9.2-dev.3'} | (set(targets) - PINS.keys()) | (set(targets) if args.mode == 'current' else set()))
    for target in sorted(targets, key=lambda v: v != PIN_STABLE):
        rt = matrix[target]; sub = work/target; sub.mkdir()
        try:
            row = run_host(mpp, stock, rt, sub, prepared, args.ecj, target, target in profile_targets)
            if prepared is None: prepared = sub/'fixture'
            row['fixture_sha256'] = sha(prepared/'fixture.mpp')
        except (OSError, ValueError, subprocess.SubprocessError) as e:
            row = {'error': str(e)}
        report['hosts'][target] = dict(row, host_jar_sha256=sha(rt))
    require(sha(mpp) == pin, 'MPP mutated by a host')
    data = json.dumps(report, indent=2, sort_keys=True)
    print(data); (work/'receipt.json').write_text(data+'\n')
    require(all('error' not in row for row in report['hosts'].values()), 'one or more compatibility lanes failed; see receipt')
    # An upstream update must not silently convert a loading/fixture smoke into
    # a successful released-MPP stock apply. The authorized host performs it.
    if args.mode == 'watch' and not stock and any(t not in PINS for t in targets):
        raise ValueError('NEW UPSTREAM: public MPP smoke passed; real private-stock apply REQUIRED')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=('baseline', 'current', 'full', 'watch'), required=True)
    p.add_argument('--work', required=True, type=Path)
    p.add_argument('--cache', required=True, type=Path)
    p.add_argument('--force', action='store_true', help='watch: retest even a verified unchanged public tuple')
    p.add_argument('--ecj', type=Path, help='optional pre-verified local ECJ when javac is unavailable')
    p.add_argument('--mpp', type=Path); p.add_argument('--sha256'); p.add_argument('--stock', type=Path)
    main(p.parse_args())
