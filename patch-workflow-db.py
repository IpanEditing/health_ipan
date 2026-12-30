"""Menulis workflow ke database n8n yang sedang berhenti.

Pemakaian:
  python n8n/patch-workflow-db.py <path-database.sqlite> <path-workflow.json>

Dipakai oleh apply-workflow.ps1. Jangan dijalankan saat n8n masih hidup.
"""

import json
import sqlite3
import sys
import uuid
from datetime import datetime, timezone

if len(sys.argv) != 3:
    raise SystemExit("Usage: patch-workflow-db.py <database.sqlite> <workflow.json>")

DB, WF_FILE = sys.argv[1], sys.argv[2]

baru = json.load(open(WF_FILE, encoding="utf-8"))[0]
WID = baru["id"]
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

cols = [r[1] for r in c.execute("PRAGMA table_info(workflow_entity)")]
rows = list(c.execute("SELECT * FROM workflow_entity WHERE id=?", (WID,)))

versi = str(uuid.uuid4())
now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f")
nodes = json.dumps(baru["nodes"], ensure_ascii=False)
conns = json.dumps(baru["connections"], ensure_ascii=False)
settings = json.dumps(baru.get("settings", {"executionOrder": "v1"}))
static_data = json.dumps(baru.get("staticData")) if baru.get("staticData") else "{}"
pin_data = json.dumps(baru.get("pinData", {}))
node_groups = json.dumps(baru.get("nodeGroups", []))

if rows:
    c.execute(
        """UPDATE workflow_entity
           SET nodes=?, connections=?, settings=?, versionId=?, activeVersionId=?,
               versionCounter=versionCounter+1, updatedAt=?, active=?
           WHERE id=?""",
        (
            nodes,
            conns,
            settings,
            versi,
            versi,
            now,
            1 if baru.get("active") else 0,
            WID,
        ),
    )
else:
    # Workflow baru: buat barisnya, lalu daftarkan ke project Personal.
    project = c.execute("SELECT projectId FROM shared_workflow LIMIT 1").fetchone()
    project_id = project[0] if project else "Zd5ny34lPXPAbhcz"

    c.execute(
        """INSERT INTO workflow_entity
           (id, name, active, nodes, connections, settings, staticData, pinData,
            versionId, triggerCount, meta, parentFolderId, createdAt, updatedAt,
            isArchived, versionCounter, description, activeVersionId, nodeGroups,
            sourceWorkflowId)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            WID,
            baru["name"],
            1 if baru.get("active") else 0,
            nodes,
            conns,
            settings,
            static_data,
            pin_data,
            versi,
            0,
            '{"templateCredsSetupCompleted":true}',
            None,
            now,
            now,
            0,
            1,
            None,
            versi,
            node_groups,
            None,
        ),
    )

    c.execute(
        """INSERT OR IGNORE INTO shared_workflow
           (workflowId, projectId, role, createdAt, updatedAt)
           VALUES (?,?,?,?,?)""",
        (WID, project_id, "workflow:owner", now, now),
    )

hcols = [r[1] for r in c.execute("PRAGMA table_info(workflow_history)")]
nilai = {
    "versionId": versi,
    "workflowId": WID,
    "authors": "[]",
    "createdAt": now,
    "updatedAt": now,
    "nodes": nodes,
    "connections": conns,
    "name": baru["name"],
    "autosaved": 0,
    "description": None,
    "nodeGroups": json.dumps(baru.get("nodeGroups", [])),
}
pakai = [k for k in hcols if k in nilai]
c.execute(
    f"INSERT INTO workflow_history ({','.join(pakai)}) VALUES ({','.join('?' * len(pakai))})",
    [nilai[k] for k in pakai],
)

pub = c.execute(
    "SELECT 1 FROM workflow_published_version WHERE workflowId=?", (WID,)
).fetchone()

if pub:
    c.execute(
        "UPDATE workflow_published_version SET publishedVersionId=?, updatedAt=? WHERE workflowId=?",
        (versi, now, WID),
    )
else:
    c.execute(
        """INSERT INTO workflow_published_version
           (workflowId, publishedVersionId, createdAt, updatedAt)
           VALUES (?,?,?,?)""",
        (WID, versi, now, now),
    )

c.commit()

cek = dict(zip(cols, list(c.execute("SELECT * FROM workflow_entity WHERE id=?", (WID,)))[0]))
print("versionId :", cek["versionId"])
print("active    :", cek["active"])
print("nodes     :", ", ".join(n["name"] for n in json.loads(cek["nodes"])))
c.close()
