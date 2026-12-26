"""Build a self-contained Windows theme archive from an audited working tree."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from manage import names

EXTRA = ['manage.py', 'runtime.json', 'README.md', 'docs/guide.md', 'third-party.md',
         'CHANGELOG.md', 'tools/package.py',
         *('docs/gallery/gptchan-' + mode + '.png' for mode in ('light', 'dark', 'narrow'))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', action='store_true', help='Update hashes after reviewing local changes')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    manifest = ROOT / 'runtime.json'
    meta = json.loads(manifest.read_bytes())
    files = names(meta['files'])
    payload = {name: (ROOT / name).read_bytes() for name in files}
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in payload.items()}
    if files != hashes:
        if not args.refresh:
            parser.error('Runtime mismatch: ' + ', '.join(n for n in files if files[n] != hashes[n]))
        meta['files'] = hashes
        manifest.write_bytes((json.dumps(meta, ensure_ascii=False, indent=2) + '\n').encode())
    payload.update({name: (ROOT / name).read_bytes() for name in EXTRA})
    args.output.mkdir(parents=True, exist_ok=True)
    label = 'Sunroom-GPTChan-' + meta['version']
    target = args.output / (label + '-win.zip')
    with ZipFile(target, 'w', compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in payload.items():
            archive.writestr(label + '/' + name, data)
    with ZipFile(target) as archive:
        if archive.testzip() is not None:
            raise RuntimeError('Archive verification failed')
    checksum = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix('.zip.sha256').write_bytes(f'{checksum}  {target.name}\n'.encode())
    print(target, checksum)


if __name__ == '__main__':
    main()
