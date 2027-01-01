"""Verify every byte listed in the self-excluding V124 manifest."""
from pathlib import Path
import hashlib,json
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
def main():
    manifest=json.loads((BASE/"V124_manifest.json").read_text())
    assert manifest["id"]=="V124" and manifest["source_head"]=="ab1c10284d62625e7b0269adbfca33ebc8e1c482"
    assert manifest["close_glb_sha256"]=="58f6cee72272f9d9d324ac72ef9a3b71b89b57aef32989fd8fce6ea0f8d20175"
    assert manifest["manifest_self_excluded"] is True
    seen=set();total=0
    for row in manifest["files"]:
        path=ROOT/row["path"]
        assert row["path"] not in seen and "/V124" in row["path"] and path.is_file()
        seen.add(row["path"]);data=path.read_bytes();total+=len(data)
        assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
    assert len(seen)==manifest["file_count"] and total==manifest["total_bytes"]
    print(f"V124 manifest verified: {len(seen)} files, {total} bytes")
if __name__=="__main__":main()

