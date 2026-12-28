"""Overlap pure Gradle compilation and independent canonical packaging in the same job."""
import os
from pathlib import Path
import re
import runpy
import sys

ROOT = Path(__file__).resolve().parents[2]
HELPERS = 'porting/patcher-compat/ci'


def run(version):
    if not re.fullmatch(r'2\.6\.[56]-dev\.[1-9][0-9]{0,2}', version):
        raise ValueError('unsupported canonical version')
    props = (ROOT / 'gradle.properties').read_text()
    if re.findall(r'(?m)^version[ \t]*=[ \t]*([^\s]+)[ \t]*$', props) != [version]:
        raise ValueError('wrong checkout version')
    dest = ROOT / 'patches/build/libs' / f'patches-{version}.mpp'
    if dest.exists() or dest.is_symlink():
        raise ValueError('refusing to overwrite an existing output')
    env = os.environ.copy()
    jdk = Path(env['JAVA_HOME_21_X64'])
    if not (jdk / 'bin/java').is_file():
        raise ValueError('canonical toolchain is unavailable')
    if version.startswith('2.6.5-dev.'):
        build = ['bash', f'{HELPERS}/build-candidate.sh', version]
    else:
        build = ['env', 'JAVA_HOME=' + str(jdk), 'PATH=' + str(jdk/'bin') + os.pathsep + env['PATH'],
                 sys.executable, '-B', f'{HELPERS}/published_base.py', '--candidate', version,
                 '--cache', str(Path(env['RUNNER_TEMP'])/'patcher-candidate-inputs')]
    compile_only = [str(ROOT/'gradlew'), ':patches:compileJava', ':patches:compileKotlin', '--no-daemon']
    runner = runpy.run_path(str(ROOT/'.github/scripts/build-private-parallel.py'))['concurrent_build']
    try:
        runner([compile_only, build], env)
        if not dest.is_file():
            raise ValueError('no verified candidate output')
    except BaseException:
        dest.unlink(missing_ok=True)
        raise


if __name__ == '__main__':
    run(sys.argv[1])
