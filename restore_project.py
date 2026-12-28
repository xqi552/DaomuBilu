#!/usr/bin/env python3
"""Verify the private repository's archive and unpack the exact project."""
from pathlib import Path
import hashlib,json,zipfile,tempfile,shutil,sys
root=Path(__file__).resolve().parent
meta=json.loads((root/"source_manifest.json").read_text())
target=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/"DaomuBilu_2.3.2"
if target.exists(): raise SystemExit("Please choose a new, empty destination; existing files are not overwritten.")
with tempfile.TemporaryDirectory() as td:
 archive=Path(td)/"verified.zip"; h=hashlib.sha256()
 with archive.open("wb") as dst:
  for part in meta["parts"]:
   p=root/part["file"]
   data=p.read_bytes()
   if len(data)!=part["bytes"] or hashlib.sha256(data).hexdigest()!=part["sha256"]:
    raise SystemExit("Part failed verification: "+p.name)
   h.update(data);dst.write(data)
 if archive.stat().st_size!=meta["archive_bytes"] or h.hexdigest()!=meta["archive_sha256"]:
  raise SystemExit("Full archive failed verification.")
 with zipfile.ZipFile(archive) as z:
  if z.testzip() is not None: raise SystemExit("ZIP CRC failed.")
  for info in z.infolist():
   path=Path(info.filename)
   if path.is_absolute() or ".." in path.parts:raise SystemExit("Invalid archive path")
  z.extractall(target)
print("Verified complete project:",target/"project/project.godot")
