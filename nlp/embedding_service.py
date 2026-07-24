import numpy as np
import streamlit as st
from sklearn.metrics.pairwise import cosine_similarity

from config.settings import (
    CROSS_ENCODER_MODEL_NAME,
    CROSS_ENCODER_SCORE_SCALE,
    EMBEDDING_MODEL_NAME,
)


@st.cache_resource(show_spinner="Loading sentence-transformer embedding model...")
def get_bi_encoder():
    """
    Load sentence-transformer embedding model once per Streamlit session.
    """
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBEDDING_MODEL_NAME)


@st.cache_resource(show_spinner="Loading cross-encoder reranking model...")
def get_cross_encoder():
    """
    Load cross-encoder model once per Streamlit session.
    """
    from sentence_transformers import CrossEncoder

    return CrossEncoder(CROSS_ENCODER_MODEL_NAME)


def encode_texts(texts):
    """
    Convert list of strings into embeddings.
    """
    if not texts:
        return np.empty((0, 0))

    model = get_bi_encoder()

    return model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=False,
        normalize_embeddings=True,
    )


def build_similarity_matrix(left_texts, right_texts):
    """
    Build cosine similarity matrix between two text lists.

    Returns:
        matrix shape = len(left_texts) x len(right_texts)
    """
    if not left_texts or not right_texts:
        return np.zeros((len(left_texts), len(right_texts)))

    left_embeddings = encode_texts(left_texts)
    right_embeddings = encode_texts(right_texts)

    return cosine_similarity(left_embeddings, right_embeddings)


def rerank_pairs(pairs):
    """
    Rerank skill pairs using cross encoder.

    Parameters:
        pairs = [
            ("Azure Data Factory", "ETL"),
            ("Power BI", "Tableau")
        ]

    Returns:
        list[float] scores from 0 to 1
    """
    if not pairs:
        return []

    try:
        model = get_cross_encoder()
        raw_scores = model.predict(pairs)

        scaled_scores = []

        for score in raw_scores:
            score = float(score)

            if CROSS_ENCODER_SCORE_SCALE:
                score = score / CROSS_ENCODER_SCORE_SCALE

            score = max(0.0, min(1.0, score))
            scaled_scores.append(score)

        return scaled_scores

    except Exception:
        return None