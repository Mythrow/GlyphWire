"""GlyphWire asset recovery; no dependencies beyond Python's standard library."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
from urllib.request import urlopen
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

MANIFEST_NAME = 'asset-manifest.json'


def checked(data, entry):
    blob = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
    if (len(data) != entry['bytes'] or blob != entry['gitBlob'] or
            ('sha256' in entry and hashlib.sha256(data).hexdigest() != entry['sha256'])):
        raise ValueError(f"asset identity mismatch: {entry['path']}")
    return data


def target(root, name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or '..' in p.parts or '\\' in name or p.as_posix() != name:
        raise ValueError(f'unsafe asset path: {name}')
    dest = root.joinpath(*p.parts)
    if not dest.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'asset escapes root: {name}')
    return dest


def entries(manifest, groups):
    if manifest['schemaVersion'] != 1:
        raise ValueError('unsupported manifest')
    all_entries = manifest['assets']
    names = [e['path'] for e in all_entries]
    if len(set(names)) != len(names) or MANIFEST_NAME in names:
        raise ValueError('duplicate or reserved asset path')
    if not groups <= {e['group'] for e in all_entries}:
        raise ValueError('unknown asset group')
    return [e for e in all_entries if e['group'] in groups]


def verified(root, entry):
    return checked(target(root, entry['path']).read_bytes(), entry)


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        name = tmp.name
        tmp.write(data)
    try:
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def pack(root, archive, manifest, selected):
    # Validate all inputs first; never leave a misleading partial archive.
    if archive.exists():
        raise FileExistsError(archive)
    payloads = [(e['path'], verified(root, e)) for e in selected]
    archive.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=archive.parent) as tmp:
        staging = Path(tmp) / 'assets.zip'
        with ZipFile(staging, 'w', compression=ZIP_DEFLATED, compresslevel=9) as z:
            for name, data in [(MANIFEST_NAME, json.dumps(manifest, sort_keys=True).encode()), *payloads]:
                zi = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                zi.compress_type = ZIP_DEFLATED
                z.writestr(zi, data)
        os.replace(staging, archive)


def from_archive(archive, manifest, selected):
    with ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != len(set(names)):
            raise ValueError('duplicate archive members')
        if json.loads(z.read(MANIFEST_NAME)) != manifest:
            raise ValueError('archive manifest differs from authoritative manifest')
        allowed = {e['path'] for e in manifest['assets']} | {MANIFEST_NAME}
        if set(names) - allowed:
            raise ValueError('unexpected archive members')
        result = {}
        for e in selected:
            if e['path'] in names:
                if z.getinfo(e['path']).file_size != e['bytes']:
                    raise ValueError('archive member size mismatch')
                result[e['path']] = checked(z.read(e['path']), e)
        return result


def recover(root, manifest, selected, archives=(), network=False, timeout=10):
    missing = []
    for e in selected:
        dest = target(root, e['path'])
        if dest.exists():
            verified(root, e)  # refuse to overwrite a mismatching local asset
        else:
            missing.append(e)
    staged = {}
    for archive in archives:
        remaining = [e for e in missing if e['path'] not in staged]
        staged.update(from_archive(archive, manifest, remaining))
    for e in missing:
        if e['path'] in staged or not network:
            continue
        for url in e.get('urls', []):
            if not url.startswith('https://'):
                raise ValueError('non-HTTPS recovery URL')
            try:
                with urlopen(url, timeout=timeout) as response:
                    data = response.read(e['bytes'] + 1)
                staged[e['path']] = checked(data, e)
                break
            except (OSError, ValueError) as exc:
                print(f"recovery unavailable: {e['path']} via {url}: {exc}")
    absent = [e['path'] for e in missing if e['path'] not in staged]
    if absent:
        raise ValueError('missing verified assets: ' + ', '.join(absent))
    for name, data in staged.items():
        atomic_write(target(root, name), data)
    for e in selected:
        verified(root, e)
    return len(staged)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('verify', 'pack', 'recover'))
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--manifest', type=Path)
    p.add_argument('--groups', default='core', help='comma-separated: core,geography,audio')
    p.add_argument('--archive', type=Path, action='append', default=[])
    p.add_argument('--network', action='store_true', help='explicitly allow pinned HTTPS downloads during recovery')
    a = p.parse_args()
    manifest = json.loads((a.manifest or a.root / 'assets/asset-manifest.json').read_text())
    selected = entries(manifest, set(a.groups.split(',')))
    if a.action == 'pack':
        if len(a.archive) != 1:
            p.error('pack requires one --archive output')
        pack(a.root, a.archive[0], manifest, selected)
    elif a.action == 'recover':
        recover(a.root, manifest, selected, a.archive, a.network)
    else:
        for e in selected:
            verified(a.root, e)
    print(f'{a.action}: {len(selected)} verified assets ({manifest["version"]})')


if __name__ == '__main__':
    main()
