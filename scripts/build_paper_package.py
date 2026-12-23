#!/usr/bin/env python3
"""Package the report's TeX inputs, build instructions and licenses with a checksum manifest."""
from pathlib import Path
import argparse
import hashlib
import os
import re
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'paper' / 'swarm-dynamics-source.zip'
SUPPORT_FILES = {
    'LICENSE', 'LICENSE-CONTENT.md', 'paper/BUILD.md', 'paper/RIGHTS.md',
    'paper/vendor/acl.sty', 'paper/vendor/acl_natbib.bst',
    'paper/vendor/LICENSE-NOTES.md', 'paper/vendor/LPPL-1.3c.txt',
    'scripts/build_paper.sh',
}
EXECUTABLE = {'scripts/build_paper.sh'}
DEFAULT_EPOCH = 1797897600  # 2026-12-22T00:00:00Z

# The article uses literal paths relative to paper/ for these three commands.
INPUT = re.compile(r'\\(input|includegraphics|bibliography)(?:\[[^\]]*\])?\{([^}]+)\}')


def packed_files():
    paper = ROOT / 'paper'
    files = set(SUPPORT_FILES)
    pending = [Path('main.tex')]
    while pending:
        name = pending.pop()
        source = paper / name
        member = source.relative_to(ROOT).as_posix()
        if member in files:
            continue
        if source.resolve() != source:
            raise ValueError(f'Non-local TeX input: {member}')
        files.add(member)
        tex = re.sub(r'(?<!\\)%[^\n]*', '', source.read_text())
        for command, argument in INPUT.findall(tex):
            for literal in argument.split(','):
                path = Path(literal.strip())
                if path.is_absolute() or '..' in path.parts:
                    raise ValueError(f'Non-local {command} in {name}: {literal}')
                if command == 'input':
                    pending.append(path if path.suffix else path.with_suffix('.tex'))
                else:
                    if command == 'bibliography':
                        path = path.with_suffix('.bib')
                    files.add((paper / path).relative_to(ROOT).as_posix())
    for name in files:
        path = ROOT / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError(f'Missing or non-local package input: {name}')
    return sorted(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--out', type=Path, default=OUT, help='archive path (default: paper/swarm-dynamics-source.zip)')
    args = parser.parse_args()
    epoch = int(os.environ.get('SOURCE_DATE_EPOCH', DEFAULT_EPOCH))
    stamp = time.gmtime(epoch)[:6]
    files = packed_files()
    manifest = []
    tmp = args.out.with_suffix('.zip.tmp')
    with zipfile.ZipFile(tmp, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for rel in files:
            data = (ROOT / rel).read_bytes()
            manifest.append(f'{hashlib.sha256(data).hexdigest()}  {rel}')
            info = zipfile.ZipInfo(rel, date_time=stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = ((0o100755 if rel in EXECUTABLE else 0o100644) & 0xFFFF) << 16
            archive.writestr(info, data, compresslevel=9)
        info = zipfile.ZipInfo('SOURCE-MANIFEST.sha256', date_time=stamp)
        info.compress_type = zipfile.ZIP_DEFLATED
        info.create_system = 3
        info.external_attr = (0o100644 & 0xFFFF) << 16
        archive.writestr(info, '\n'.join(manifest) + '\n', compresslevel=9)
    tmp.replace(args.out)
    digest = hashlib.sha256(args.out.read_bytes()).hexdigest()
    print(f'Wrote {args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out}: '
          f'{len(files)} files plus manifest, {args.out.stat().st_size} bytes, sha256 {digest}')


if __name__ == '__main__':
    main()
