"""Generate draft-2020-12 JSON Schema files for all 6 static catalog bundles."""

from __future__ import annotations

import json
from pathlib import Path

from jodachess.domain.catalog_schemas import export_catalog_json_schemas


def write_catalog_schemas(output_dir: Path) -> list[Path]:
    """Write all 6 catalog JSON Schema files deterministically to output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, schema in sorted(export_catalog_json_schemas().items()):
        target = output_dir / f"{name}.schema.json"
        payload = json.dumps(schema, indent=2, sort_keys=True) + "\n"
        target.write_text(payload, encoding="utf-8")
        written.append(target)
    return written


def main() -> int:
    """CLI entrypoint for scripts/export_catalog_schemas.py."""
    repo_root = Path(__file__).resolve().parent.parent
    schemas_dir = repo_root / "backend" / "src" / "jodachess" / "catalog" / "schemas"
    paths = write_catalog_schemas(schemas_dir)
    for path in paths:
        print(f"Exported {path.relative_to(repo_root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
