"""Menghapus koneksi yang merujuk ke node yang sudah tidak ada.

Pemakaian:
  python n8n/clean-orphan-connections.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [
    ROOT / "n8n" / "workflows" / "si-sehat.json",
    ROOT / "n8n" / "workflows" / "si-sehat-uas.json",
    ROOT / "n8n" / "workflows" / "si-sehat-uas-time.json",
]

for path in FILES:
    data = json.loads(path.read_text(encoding="utf-8"))
    diubah = False

    for wf in data:
        nama = {n["name"] for n in wf.get("nodes", [])}

        for source in list(wf.get("connections", {}).keys()):
            if source not in nama:
                print(f"{path.name}: hapus source '{source}'")
                del wf["connections"][source]
                diubah = True
                continue

            for group in wf["connections"][source].get("main", []):
                for conn in list(group):
                    if conn.get("node") not in nama:
                        print(f"{path.name}: hapus target '{conn.get('node')}' dari '{source}'")
                        group.remove(conn)
                        diubah = True

    if diubah:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"-> {path.name} diperbarui")
