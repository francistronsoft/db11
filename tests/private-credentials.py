import importlib.util
from pathlib import Path
import stat
import tempfile

script = Path(__file__).resolve().parents[1] / 'scripts/package-private-credentials.py'
spec = importlib.util.spec_from_file_location('package_credentials', script)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    source = root / 'source.env'
    source.write_text('GHCR_USER=test-account\nGHCR_TOKEN=synthetic-test-token\nUNRELATED_SECRET=must-not-be-copied\n')
    dest = module.package(source, root / 'config/installer-secrets.env')
    text = dest.read_text()
    assert 'GHCR_USER=test-account' in text and 'GHCR_TOKEN=synthetic-test-token' in text
    assert 'UNRELATED' not in text
    assert stat.S_IMODE(dest.stat().st_mode) == 0o600
    source.write_text('GHCR_USER=test-account\n')
    try:
        module.package(source, root / 'invalid.env')
    except ValueError:
        pass
    else:
        raise AssertionError('Incomplete credentials were accepted')
    assert not (root / 'invalid.env').exists()
print('PASS private credential whitelist, required fields and permissions')
