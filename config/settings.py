import os


APP_TITLE = "Smart Deploy AI Assistant"


# -----------------------------
# LLM settings
# -----------------------------

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
LLM_MAX_RETRIES = int(os.getenv("LLM_MAX_RETRIES", "2"))
NORMALIZATION_BATCH_SIZE = int(os.getenv("NORMALIZATION_BATCH_SIZE", "40"))


# -----------------------------
# Embedding model settings
# -----------------------------
# all-MiniLM-L6-v2 is fast and good for local development.
# For better accuracy but slower performance, use:
# sentence-transformers/all-mpnet-base-v2

EMBEDDING_MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL_NAME",
    "sentence-transformers/all-MiniLM-L6-v2"
)

CROSS_ENCODER_MODEL_NAME = os.getenv(
    "CROSS_ENCODER_MODEL_NAME",
    "cross-encoder/stsb-distilroberta-base"
)

# STS-B cross encoders usually output 0 to 5.
# We divide by 5 to convert to 0 to 1.
CROSS_ENCODER_SCORE_SCALE = 5.0


# -----------------------------
# Skill matching settings
# -----------------------------

TOP_K_FOR_RERANK = 5
MAX_ONTOLOGY_CANDIDATES = 5

STRONG_MATCH_THRESHOLD = 0.85
PARTIAL_MATCH_THRESHOLD = 0.60

AMBIGUOUS_SCORE_LOW = 0.35
AMBIGUOUS_SCORE_HIGH = 0.75


# -----------------------------
# Utilization filtering settings
# -----------------------------

UTILIZATION_AVG_THRESHOLD = 50.0
AVAILABLE_RESOURCE_TYPE = "not dedicated"


# -----------------------------
# Display settings
# -----------------------------

MINIMUM_DISPLAY_MATCH_SCORE = 0.0