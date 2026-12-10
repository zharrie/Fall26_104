"""Validated JSON reads and atomic writes. Never silently overwrite bad data."""
import json
import os
from pathlib import Path
import tempfile
from exceptions import DataFileError

def load_json(path):
    path = Path(path)
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except FileNotFoundError as exc:
        raise DataFileError(f'Missing data file: {path}. Restore it or create a valid JSON list [].') from exc
    except json.JSONDecodeError as exc:
        raise DataFileError(f'Corrupt JSON in {path}: line {exc.lineno}, column {exc.colno}. Repair the file; it was not overwritten.') from exc
    except PermissionError as exc:
        raise DataFileError(f'Permission denied reading {path}.') from exc
    except (OSError, UnicodeError) as exc:
        raise DataFileError(f'Cannot read {path}: {exc}') from exc

def save_json(path, data):
    path, temporary = Path(path), None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(data, handle, indent=2, allow_nan=False)
            handle.write('\n'); handle.flush(); os.fsync(handle.fileno())
        os.replace(temporary, path)
    except PermissionError as exc:
        raise DataFileError(f'Permission denied saving {path}; original data preserved.') from exc
    except (OSError, ValueError, TypeError) as exc:
        raise DataFileError(f'Cannot save {path}: {exc}') from exc
    finally:
        if temporary is not None and temporary.exists():
            try:
                temporary.unlink()
            except OSError:
                pass
