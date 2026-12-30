"""Memisahkan cabang jadwal dari workflow si-sehat UAS.

Hasil:
  n8n/workflows/si-sehat-uas.json      → hanya Webhook /predict-uas
  n8n/workflows/si-sehat-uas-time.json → Jadwal Monitoring + notifikasi
"""

import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTAMA = ROOT / "n8n" / "workflows" / "si-sehat-uas.json"
WAKTU = ROOT / "n8n" / "workflows" / "si-sehat-uas-time.json"

jadwal_nama = {
    "Jadwal Monitoring",
    "Ambil Data UMKM",
    "Ringkas Data",
    "Ada yang Perlu Perhatian?",
    "Pesan Monitoring",
    "Kirim Notifikasi Jadwal",
}

wf = json.loads(UTAMA.read_text(encoding="utf-8"))[0]

node_waktu = [n for n in wf["nodes"] if n["name"] in jadwal_nama]
conn_waktu = {k: v for k, v in wf["connections"].items() if k in jadwal_nama}

for n in node_waktu:
    n["id"] = str(uuid.uuid4())

wf_waktu = {
    "id": "e9c7b1a4-5d2f-4a83-b6c0-8f1e2d3a4c57",
    "name": "si-sehat UAS Time",
    "active": True,
    "isArchived": False,
    "nodes": node_waktu,
    "connections": conn_waktu,
    "settings": wf.get("settings", {"executionOrder": "v1"}),
    "staticData": None,
    "pinData": {},
}

wf_utama = dict(wf)
wf_utama["nodes"] = [n for n in wf["nodes"] if n["name"] not in jadwal_nama]
wf_utama["connections"] = {
    k: v for k, v in wf["connections"].items() if k not in jadwal_nama
}
wf_utama["staticData"] = None

UTAMA.write_text(json.dumps([wf_utama], ensure_ascii=False, indent=2), encoding="utf-8")
WAKTU.write_text(json.dumps([wf_waktu], ensure_ascii=False, indent=2), encoding="utf-8")

print("si-sehat UAS     :", [n["name"] for n in wf_utama["nodes"]])
print("si-sehat UAS Time:", [n["name"] for n in wf_waktu["nodes"]])
