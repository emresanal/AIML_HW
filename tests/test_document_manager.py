from pathlib import Path
from src import document_manager


def test_save_document_integrity(tmp_path, monkeypatch):
    monkeypatch.setattr(document_manager, "UPLOAD_DIR", tmp_path)

    original = Path(__file__).parent / "fixtures" / "sample.png"

    content = original.read_bytes()

    saved_path = document_manager.save_document(
        original.name,
        content
    )

    assert saved_path.exists()
    assert saved_path.read_bytes() == content