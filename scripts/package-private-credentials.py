#!/usr/bin/env python3
"""Copy only registry credentials into a private offline kit; never print values."""
import os
from pathlib import Path
import shlex
import sys

def package(source, destination):
    values = {}
    for line in Path(source).read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.removeprefix('export ').split('=', 1)
        if key.strip() in {'TRONSOFTOS_GHCR_REGISTRY', 'GHCR_REGISTRY', 'TRONSOFTOS_GHCR_USER', 'GHCR_USER', 'TRONSOFTOS_GHCR_TOKEN', 'GHCR_TOKEN'}:
            parts = shlex.split(value, comments=False)
            values[key.strip()] = parts[0] if len(parts) == 1 else ''
    registry = values.get('TRONSOFTOS_GHCR_REGISTRY') or values.get('GHCR_REGISTRY') or 'ghcr.io'
    user = values.get('TRONSOFTOS_GHCR_USER') or values.get('GHCR_USER')
    token = values.get('TRONSOFTOS_GHCR_TOKEN') or values.get('GHCR_TOKEN')
    if registry != 'ghcr.io' or not user or not token or any(c.isspace() for c in user + token):
        raise ValueError('Arquivo local nao contem credenciais GHCR completas e validas.')
    dest = Path(destination)
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = f'TRONSOFTOS_GHCR_REGISTRY={registry}\nTRONSOFTOS_GHCR_USER={user}\nTRONSOFTOS_GHCR_TOKEN={token}\n'
    fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(data)
    return dest

if __name__ == '__main__':
    package(sys.argv[1], sys.argv[2])
    print('Credenciais GHCR incluidas no pacote privado (valores omitidos).')
