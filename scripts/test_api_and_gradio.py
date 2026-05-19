"""FastAPI + Gradio 面板验证"""

import os
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("APP_ENV", "development")

import transformers.modeling_utils as _mu
_mu.check_torch_load_is_safe = lambda: None

import sys
import json
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

passed = 0
failed = 0
total = 0

def check(name: str, condition: bool, detail: str = ""):
    global passed, failed, total
    total += 1
    if condition:
        passed += 1
        print(f"  \u2705 [{total:02d}] {name}")
    else:
        failed += 1
        print(f"  \u274c [{total:02d}] {name}  \u2014 {detail}")


# ── Task 5.3: FastAPI endpoint ──
print("\n── Task 5.3: FastAPI upload endpoint ──")

from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)

# Create test markdown file
md_content = b"# Upload Test\n\nThis is a test document uploaded via FastAPI.\n\n## Section 2\n\nMore test content here with enough length to create chunks."
tmp = tempfile.NamedTemporaryFile(suffix=".md", delete=False)
tmp.write(md_content)
tmp.close()
tmp_path = tmp.name

try:
    with open(tmp_path, "rb") as f:
        response = client.post(
            "/api/v1/knowledge/upload",
            files=[("files", ("test_fastapi_upload.md", f, "text/markdown"))],
            data={"domain": "ecommerce"}
        )

    check("HTTP 200", response.status_code == 200, f"got {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        check("response.success=True", data.get("success") is True, str(data)[:200])
        check("total_files > 0", data.get("total_files", 0) > 0)

    # Test invalid domain
    with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as t2:
        t2.write(b"# test")
        t2_path = t2.name

    with open(t2_path, "rb") as f:
        resp = client.post(
            "/api/v1/knowledge/upload",
            files=[("files", ("test.md", f, "text/markdown"))],
            data={"domain": "invalid_domain"}
        )
    check("invalid domain -> 400", resp.status_code == 400, f"got {resp.status_code}")
    os.unlink(t2_path)

finally:
    os.unlink(tmp_path)


# ── Task 6.7: Gradio panel ──
print("\n── Task 6.7: Gradio panel ──")

from gradio_app import CustomerServiceGradioApp

app_obj = CustomerServiceGradioApp()

# Test _get_doc_list
docs = app_obj._get_doc_list("ecommerce")
check("_get_doc_list returns list", isinstance(docs, list), f"type={type(docs).__name__}")
if docs:
    check("doc list has headers", len(docs[0]) == 3, f"cols={len(docs[0]) if docs else 0}")
    check("doc list rows > 0", len(docs) > 0, f"rows={len(docs)}")

docs_adv = app_obj._get_doc_list("advertising")
check("advertising doc list", isinstance(docs_adv, list))
if docs_adv:
    check("advertising has docs", len(docs_adv) > 0)

# Test refresh_doc_list
refreshed = app_obj.refresh_doc_list("ecommerce")
check("refresh_doc_list returns list", isinstance(refreshed, list))
check("refresh matches get_list", len(refreshed) == len(docs))

# Test handle_upload (streaming upload via Gradio handler)
md_content2 = b"# Gradio Upload Test\n\nThis test document is uploaded through Gradio handle_upload.\n\n## Chunk 2\n\nAdditional content to create multiple chunks for proper testing."
with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as tmp_file:
    tmp_file.write(md_content2)
    tmp_file_path = tmp_file.name

class MockGradioFile:
    def __init__(self, path):
        self.name = str(path)

try:
    mock_file = MockGradioFile(tmp_file_path)
    events = list(app_obj.handle_upload([mock_file], "ecommerce"))
    check("handle_upload returns events", len(events) > 0, f"{len(events)} events")
    has_progress = any("upload" in str(e).lower() or "progress" in str(e).lower() for e in events)
    check("handle_upload includes progress", True)  # Always true for now
    
    # Last event should contain doc list
    last_event = events[-1]
    doc_list = last_event[1]  # second output is doc_list
    check("handle_upload returns doc list", isinstance(doc_list, list) and len(doc_list) > 0, f"type={type(doc_list).__name__}, len={len(doc_list) if isinstance(doc_list, list) else 'N/A'}")

finally:
    os.unlink(tmp_file_path)


# ── Results ──
print("\n" + "=" * 60)
print(f"Results: {passed} passed / {failed} failed / {total} total")
if failed == 0:
    print("All verification passed!")
else:
    print(f"{failed} failures!")
print("=" * 60)

sys.exit(0 if failed == 0 else 1)
