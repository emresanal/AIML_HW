from pathlib import Path
from src import document_manager, chunker, pdf_parser, image_parser, embedding, retriever, reranker, rag_pipeline
from difflib import SequenceMatcher
import json
import pymupdf
import numpy as np
import pytest

EXPECTED_TEXT = "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum."

def normalize_text(text: str) -> str:
    return " ".join(text.split())

# ==================================================
# Document Manager Tests
# ==================================================


def test_save_document_integrity(tmp_path, monkeypatch):
    monkeypatch.setattr(document_manager, "UPLOAD_DIR", tmp_path)

    original = Path(__file__).parent / "fixtures" / "sample.png"

    content = original.read_bytes()

    saved_path = document_manager.save_document(
        original.name,
        content
    )

    assert saved_path.exists()
    assert saved_path.name == original.name
    assert saved_path.read_bytes() == content

def test_save_extracted_data(tmp_path, monkeypatch):
    monkeypatch.setattr(document_manager, "EXTRACT_DIR", tmp_path)

    data = {
        "filename": "sample.pdf",
        "page_count": 1,
        "pages": [
            {
                "page_number": 1,
                "text": "Sample text."
            }
        ]
    }

    saved_path = document_manager.save_extracted_data(
        "sample.pdf",
        data
    )

    assert saved_path.exists()

    with open(saved_path, encoding="utf-8") as f:
        loaded_data = json.load(f)

    assert loaded_data == data

def test_delete_all_documents(tmp_path, monkeypatch):
    # Create temporary directories
    upload_dir = tmp_path / "uploaded"
    extract_dir = tmp_path / "extracted"
    chunk_dir = tmp_path / "extracted_chunks"
    embeddings_dir = tmp_path / "embeddings"

    # Redirect document manager directories
    monkeypatch.setattr(document_manager, "UPLOAD_DIR", upload_dir)
    monkeypatch.setattr(document_manager, "EXTRACT_DIR", extract_dir)
    monkeypatch.setattr(document_manager, "EXTRACT_CHUNK_DIR", chunk_dir)
    monkeypatch.setattr(document_manager, "EMBEDDINGS_DIR", embeddings_dir)

    directories = [
        upload_dir,
        extract_dir,
        chunk_dir,
        embeddings_dir
    ]

    # Create directories
    for directory in directories:
        directory.mkdir()

    # Create dummy files
    files = [
        upload_dir / "sample.pdf",
        extract_dir / "sample.pdf_ext.json",
        chunk_dir / "sample.pdf_chunks.json",
        embeddings_dir / "sample.pdf_embeddings.npy"
    ]

    for file in files:
        file.write_bytes(b"dummy content")
        assert file.exists()

    # Execute deletion
    document_manager.delete_all_documents()

    # Verify deletion
    for file in files:
        assert not file.exists()


def test_save_chunks(tmp_path, monkeypatch):
    monkeypatch.setattr(document_manager, "EXTRACT_CHUNK_DIR", tmp_path)

    chunks = [
        {
            "chunk_id": "sample.pdf_1_0",
            "filename": "sample.pdf",
            "page_number": 1,
            "chunk_index": 0,
            "text": "First chunk."
        },
        {
            "chunk_id": "sample.pdf_1_1",
            "filename": "sample.pdf",
            "page_number": 1,
            "chunk_index": 1,
            "text": "Second chunk."
        }
    ]

    saved_path = document_manager.save_chunks("sample.pdf", chunks)

    assert saved_path.exists()
    assert saved_path.name == "sample.pdf_chunks.json"

    with open(saved_path, encoding="utf-8") as f:
        loaded_chunks = json.load(f)

    assert loaded_chunks == chunks


def test_save_embeddings(tmp_path, monkeypatch):
    monkeypatch.setattr(document_manager, "EMBEDDINGS_DIR", tmp_path)

    embeddings = np.array([
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ], dtype=np.float32)

    saved_path = document_manager.save_embeddings(
        "sample.pdf",
        embeddings
    )

    assert saved_path.exists()
    assert saved_path.name == "sample.pdf_embeddings.npy"

    loaded_embeddings = np.load(saved_path)

    assert loaded_embeddings.shape == embeddings.shape
    assert loaded_embeddings.dtype == embeddings.dtype
    assert np.array_equal(loaded_embeddings, embeddings)

# ==================================================
# Chunker Tests
# ==================================================

def test_chunk_size():
    document = {
        "filename": "sample.pdf",
        "pages": [
            {
                "page_number": 1,
                "text": "one two three four five six"
            }
        ]
    }

    chunks = chunker.chunk_document(
        document,
        chunk_size=3,
        overlap=0
    )

    assert len(chunks) == 2

    assert chunks[0]["text"] == "one two three"
    assert chunks[1]["text"] == "four five six"

def test_chunk_overlap():
    document = {
            "filename": "sample.pdf",
            "pages": [
                {
                    "page_number": 1,
                    "text": "one two three four five six"
                }
            ]
        }
    
    chunks = chunker.chunk_document(
        document,
        chunk_size=4,
        overlap=2
    )
    
    assert len(chunks) == 2

    first_chunk = chunks[0]["text"].split()
    second_chunk = chunks[1]["text"].split()

    assert first_chunk[-2:] == second_chunk[:2]
    assert chunks[0]["text"] == "one two three four"
    assert chunks[1]["text"] == "three four five six"

def test_chunk_metadata():
    document = {
        "filename": "sample.pdf",
        "pages": [
            {
                "page_number": 1,
                "text": "one two three four"
            },
            {
                "page_number": 2,
                "text": "five six seven eight"
            }
        ]
    }

    chunks = chunker.chunk_document(
        document,
        chunk_size=2,
        overlap=0
    )

    assert len(chunks) == 4

    assert all(
        chunk["filename"] == "sample.pdf"
        for chunk in chunks
    )

    assert [c["page_number"] for c in chunks] == [1, 1, 2, 2]
    assert [c["chunk_index"] for c in chunks] == [0, 1, 0, 1]

    assert [c["chunk_id"] for c in chunks] == [
        "sample.pdf_1_0",
        "sample.pdf_1_1",
        "sample.pdf_2_0",
        "sample.pdf_2_1"
    ]

def test_chunk_empty_text():
    document = {
        "filename": "empty.pdf",
        "pages": [
            {
                "page_number": 1,
                "text": "   \n\t "
            }
        ]
    }

    chunks = chunker.chunk_document(document)

    assert chunks == []

@pytest.mark.parametrize(
    "chunk_size, overlap",
    [
        (0, 0),
        (-1, 0),
        (100, -10),
        (100, 100),
        (100, 150)
    ]
)
def test_chunk_invalid_parameters(chunk_size, overlap):
    document = {
        "filename": "sample.pdf",
        "pages": [
            {
                "page_number": 1,
                "text": "Sample text."
            }
        ]
    }

    with pytest.raises(ValueError):
        chunker.chunk_document(
            document,
            chunk_size=chunk_size,
            overlap=overlap
        )

# ==================================================
# PDF Parser Tests
# ==================================================

def test_native_pdf_extraction():
    path = Path(__file__).parent / "fixtures" / "sample.pdf"

    data = pdf_parser.parse_pdf(path)

    assert data["filename"] == "sample.pdf"
    assert data["file_type"] == "pdf"
    assert data["page_count"] == 1

    assert data["pages"][0]["page_number"] == 1
    assert data["pages"][0]["extraction_method"] == "native"
    assert normalize_text(data["pages"][0]["text"]) == EXPECTED_TEXT

def test_ocr_fallback_extraction():
    path = Path(__file__).parent / "fixtures" / "sample_fallback.pdf"

    data = pdf_parser.parse_pdf(path)

    with pymupdf.open(path) as document:
        assert not document[0].get_text().strip()

    assert data["filename"] == path.name
    assert data["file_type"] == "pdf"
    assert data["page_count"] == 1
    
    assert data["pages"][0]["page_number"] == 1
    assert data["pages"][0]["extraction_method"] == "ocr"

    extracted_text = normalize_text(data["pages"][0]["text"])

    similarity = SequenceMatcher(
        None,
        EXPECTED_TEXT,
        extracted_text
    ).ratio()

    print(f"OCR similarity: {similarity:.2%}")
    assert similarity >= 0.95, f"OCR similarity: {similarity:.2%}"

# ==================================================
# OCR Parser Tests
# =================================================

def test_ocr_extraction():
    path = Path(__file__).parent / "fixtures" / "sample.png"

    data = image_parser.parse_image(path)

    assert data["filename"] == "sample.png"
    assert data["file_type"] == "png"
    assert data["page_count"] == 1

    assert data["pages"][0]["page_number"] == 1
    assert data["pages"][0]["extraction_method"] == "ocr"

    extracted_text = normalize_text(data["pages"][0]["text"])

    similarity = SequenceMatcher(
        None,
        EXPECTED_TEXT,
        extracted_text
    ).ratio()

    print(f"OCR similarity: {similarity:.2%}")
    assert similarity >= 0.95, f"OCR similarity: {similarity:.2%}"

# ==================================================
# Embedding Tests
# ==================================================

def test_embedding_shape():
    chunks = [
        {"text": "First sample text."},
        {"text": "Second sample text."},
        {"text": "Third sample text."}
    ]

    embeddings = embedding.embed_chunks(chunks)

    assert embeddings.shape == (3, 384)
    assert np.isfinite(embeddings).all()

    query = embedding.embed_query("Sample question")

    assert query.shape == (384,)
    assert np.isfinite(query).all()

def test_embedding_normalization():
    chunks = [
        {"text": "Embedded software development."},
        {"text": "Machine learning applications."}
    ]

    embeddings = embedding.embed_chunks(chunks)

    norms = np.linalg.norm(embeddings, axis=1)

    assert np.allclose(norms, 1.0, atol=1e-6)

    query = embedding.embed_query("Software development")

    assert np.isclose(
        np.linalg.norm(query),
        1.0,
        atol=1e-6
    )


# ==================================================
# Retriever Tests
# ==================================================

def test_retrieval_ranking(monkeypatch):
    chunks = [
        {"chunk_id": "A", "text": "First chunk."},
        {"chunk_id": "B", "text": "Second chunk."},
        {"chunk_id": "C", "text": "Third chunk."}
    ]

    embeddings = np.array([
        [0.0, 1.0],
        [0.8, 0.6],
        [1.0, 0.0]
    ])

    query = np.array([1.0, 0.0])

    monkeypatch.setattr(
        embedding,
        "embed_query",
        lambda _: query
    )

    results = retriever.retrieve(
        "Sample question",
        chunks,
        embeddings,
        top_k=3
    )

    assert [r["chunk_id"] for r in results] == [
        "C", "B", "A"
    ]

    assert np.allclose(
        [r["score"] for r in results],
        [1.0, 0.8, 0.0]
    )

    assert all("score" not in chunk for chunk in chunks)

def test_retrieval_top_k(monkeypatch):
    chunks = [
        {"chunk_id": "A"},
        {"chunk_id": "B"},
        {"chunk_id": "C"}
    ]

    embeddings = np.array([
        [0.0, 1.0],
        [0.8, 0.6],
        [1.0, 0.0]
    ])

    monkeypatch.setattr(
        embedding,
        "embed_query",
        lambda _: np.array([1.0, 0.0])
    )

    results = retriever.retrieve(
        "Sample question",
        chunks,
        embeddings,
        top_k=2
    )

    assert len(results) == 2
    assert results[0]["chunk_id"] == "C"
    assert results[1]["chunk_id"] == "B"

def test_retrieval_empty_index():
    results = retriever.retrieve(
        "Sample question",
        [],
        np.empty((0, 384)),
        top_k=5
    )

    assert results == []

def test_load_index_mismatch(tmp_path, monkeypatch):
    monkeypatch.setattr(
        retriever, "EXTRACT_CHUNK_DIR", tmp_path
    )

    monkeypatch.setattr(
        retriever, "EMBEDDINGS_DIR", tmp_path
    )

    chunks = [
        {"text": "First chunk."},
        {"text": "Second chunk."}
    ]

    with open(
        tmp_path / "sample.pdf_chunks.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(chunks, f)

    np.save(
        tmp_path / "sample.pdf_embeddings.npy",
        np.zeros((1, 384))
    )

    with pytest.raises(ValueError, match="Chunk-embedding mismatch"):
        retriever.load_index()

# ==================================================
# Reranker Tests
# ==================================================

def test_reranking_order(monkeypatch):
    results = [
        {"chunk_id": "A", "text": "First chunk", "score": 0.9},
        {"chunk_id": "B", "text": "Second chunk", "score": 0.8},
        {"chunk_id": "C", "text": "Third chunk", "score": 0.7}
    ]

    class MockModel:
        def predict(self, pairs):
            assert pairs == [
                ("Sample question", "First chunk"),
                ("Sample question", "Second chunk"),
                ("Sample question", "Third chunk")
            ]

            return np.array([0.2, 0.9, 0.5])

    monkeypatch.setattr(
        reranker,
        "get_model",
        lambda: MockModel()
    )

    ranked = reranker.rerank(
        "Sample question",
        results,
        top_k=2
    )

    assert len(ranked) == 2
    assert [r["chunk_id"] for r in ranked] == ["B", "C"]

    assert np.allclose(
        [r["rerank_score"] for r in ranked],
        [0.9, 0.5]
    )

    assert ranked[0]["score"] == 0.8
    assert all("rerank_score" not in r for r in results)


# ==================================================
# RAG Pipeline Tests
# ==================================================

def test_build_context():
    results = [
        {
            "filename": "sample.pdf",
            "page_number": 1,
            "text": "First document content."
        },
        {
            "filename": "another.pdf",
            "page_number": 3,
            "text": "Second document content."
        }
    ]

    expected_context = (
        "[Source: sample.pdf, Page 1]\n"
        "First document content.\n\n"
        "[Source: another.pdf, Page 3]\n"
        "Second document content."
    )

    context = rag_pipeline.build_context(results)

    assert context == expected_context

def test_empty_index_response(monkeypatch):
    monkeypatch.setattr(
        retriever,
        "load_index",
        lambda: ([], np.empty((0, 384)))
    )

    def unexpected_llm_call(*args, **kwargs):
        pytest.fail("LLM should not be called with an empty index.")

    monkeypatch.setattr(
        rag_pipeline.llm,
        "generate_response",
        unexpected_llm_call
    )

    response = rag_pipeline.answer_question(
        "Sample question"
    )

    assert response == "No relevant document content found."

def test_answer_generation(monkeypatch):
    chunks = [
        {
            "filename": "sample.pdf",
            "page_number": 1,
            "text": "The nominal voltage is 24 V."
        }
    ]

    embeddings = np.array([[1.0, 0.0]])
    load_calls = []

    def mock_load_index():
        load_calls.append(1)
        return chunks, embeddings

    monkeypatch.setattr(
        retriever,
        "load_index",
        mock_load_index
    )

    def mock_retrieve(question, chunks, embeddings, top_k):
        assert question == "What is the nominal voltage?"
        assert top_k == 15

        return chunks

    monkeypatch.setattr(
        retriever,
        "retrieve",
        mock_retrieve
    )

    def mock_rerank(question, results, top_k):
        assert top_k == 3
        return results

    monkeypatch.setattr(
        reranker,
        "rerank",
        mock_rerank
    )

    def mock_generate_response(question, context):
        assert question == "What is the nominal voltage?"

        assert context == (
            "[Source: sample.pdf, Page 1]\n"
            "The nominal voltage is 24 V."
        )

        return "The nominal voltage is 24 V."

    monkeypatch.setattr(
        rag_pipeline.llm,
        "generate_response",
        mock_generate_response
    )

    response = rag_pipeline.answer_question(
        "What is the nominal voltage?",
        top_k=3,
        use_reranking=True,
        rerank_candidates=15
    )

    assert response == "The nominal voltage is 24 V."
    assert len(load_calls) == 1