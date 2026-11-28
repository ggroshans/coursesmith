"""publish build: the complete-course EPUB (and, on request, unit EPUBs), into build/epubs/<subject>/."""
import hashlib
import json

from .. import config
from ..util import now_iso, write_json
from . import figures
from .edition import Edition


def build(subject, units=None, complete=True, all_units=False, log=print):
    ed = Edition(subject)
    figures.ERRORS.clear()
    out_dir = config.EPUB_DIR / subject.slug
    out_dir.mkdir(parents=True, exist_ok=True)
    wanted = set(units or [])
    manifest = {"subject": subject.slug, "built": now_iso(), "units": {}, "complete": None}
    old = out_dir / "manifest.json"
    if (wanted or not all_units) and old.exists():
        manifest["units"] = json.loads(old.read_text(encoding="utf-8")).get("units", {})
    sizes = []
    for u in ed.units:
        if (wanted and u["n"] not in wanted) or not (wanted or all_units):
            continue
        path, size = ed.build_unit(u, out_dir)
        sizes.append(size)
        manifest["units"][str(u["n"])] = {"file": path.name, "bytes": size, "title": ed.unit_title(u),
                                          "sha1": hashlib.sha1(path.read_bytes()).hexdigest()}
    if complete and not wanted:
        path, size = ed.build_complete(out_dir)
        manifest["complete"] = {"file": path.name, "bytes": size, "title": f"{subject.title} — the complete course",
                                "sha1": hashlib.sha1(path.read_bytes()).hexdigest()}
    write_json(old, manifest)
    for eid, k, msg in dict.fromkeys(figures.ERRORS):
        log(f"  [publish] {eid}: figure {k} did not draw and was left out: {msg}")
    if sizes:
        log(f"[publish] {len(sizes)} unit EPUBs in {out_dir.relative_to(config.ROOT)} "
            f"({min(sizes) // 1024}-{max(sizes) // 1024} KB)"
            + (f"; complete edition {manifest['complete']['bytes'] // 1024} KB" if manifest.get("complete") else ""))
    return manifest
