# Chunking
CHUNK_SIZE = 300
CHUNK_OVERLAP = 50

# Retrieval
TOP_K = 3

# Reranking
USE_RERANKING = False
RERANK_CANDIDATES = 10

# Models
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
RERANKER_MODEL = "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1"
LLM_MODEL = "openai/gpt-oss-20b"

DEVICE = "cpu"