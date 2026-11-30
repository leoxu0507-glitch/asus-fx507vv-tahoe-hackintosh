"""Recreate a historical EFI in a new local folder from pinned upstream assets."""

import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import urllib.request
import zipfile


ARCHIVE = Path(__file__).resolve().parent


def verified(data, expected, label):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'SHA-256 mismatch: {label}')
    return data


def main():
    lock = json.loads((ARCHIVE / 'efi-lock.json').read_text(encoding='utf-8'))
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('profile', choices=lock['profiles'])
    cli.add_argument('destination', type=Path, help='A new directory to receive EFI/')
    cli.add_argument('--cache', type=Path, help='Optional download cache')
    args = cli.parse_args()
    files = lock['profiles'][args.profile]
    if args.destination.exists():
        cli.error('destination already exists')
    downloads = {}
    built = {}
    for relative, entry in files.items():
        path = PurePosixPath(relative)
        if path.is_absolute() or '..' in path.parts or '\\' in relative:
            raise ValueError(f'Unexpected relative path: {relative}')
        if 'local' in entry:
            data = (ARCHIVE / entry['local']).read_bytes()
        else:
            key = entry['asset']
            asset = lock['assets'][key]
            if key not in downloads:
                url = asset['url']
                if not url.startswith(('https://github.com/', 'https://raw.githubusercontent.com/')):
                    raise ValueError(f'Unexpected download host: {url}')
                cached = args.cache / (key + '-' + url.rsplit('/', 1)[-1]) if args.cache else None
                if cached is not None and cached.is_file():
                    payload = cached.read_bytes()
                else:
                    print(f'Downloading {url.rsplit("/", 1)[-1]}')
                    request = urllib.request.Request(url, headers={'User-Agent': 'FX507VV-archive'})
                    with urllib.request.urlopen(request, timeout=60) as response:
                        payload = response.read()
                verified(payload, asset['sha256'], url)
                if cached is not None and not cached.exists():
                    cached.parent.mkdir(parents=True, exist_ok=True)
                    cached.write_bytes(payload)
                downloads[key] = zipfile.ZipFile(io.BytesIO(payload)) if 'member' in entry else payload
            payload = downloads[key]
            data = payload.read(entry['member']) if 'member' in entry else payload
        built[path] = verified(data, entry['sha256'], relative)
    args.destination.mkdir(parents=True)
    for path, data in built.items():
        target = args.destination / 'EFI' / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(f'Verified {len(built)} files. EFI assembled at {args.destination / "EFI"}. Fill in your own SMBIOS identifiers before use.')


if __name__ == '__main__':
    main()
