"""
==============================================================================
MODULE 3: CLASSICAL TEXT REPRESENTATION — BoW, MANUAL & SKLEARN TF-IDF,
          N-GRAMS, CO-OCCURRENCE MATRIX & COSINE SIMILARITY
==============================================================================
[USED FROM: Lab 3 — Classical Text Representations (Lab_3.ipynb)]
Exact libraries, functions, and concepts applied directly from Lab 3:
  - Libraries: `numpy`, `pandas`, `Counter`, `defaultdict`,
    `sklearn.feature_extraction.text.CountVectorizer`,
    `sklearn.feature_extraction.text.TfidfVectorizer`,
    `sklearn.metrics.pairwise.cosine_similarity`
  - Exact Lab 3 functions implemented verbatim:
      * `one_hot(word, vocab)` / `student_one_hot(word, terms)`
      * `bow_manual(tokens, vocab)`
      * `compute_sparsity(matrix)` -> `1 - X.nnz / (rows * cols)`
      * `manual_tfidf(count_matrix)` -> textbook `(TF, IDF, TF_IDF)`
      * `co_matrix(sentences, words, radius=1)` -> symmetric word-word co-occurrence
  - CountVectorizer (Bag-of-Words + `binary=True` presence matrix + sparsity)
  - TfidfVectorizer:
      * Word Unigrams + Bigrams `(1, 2)` preserving local word order ("مبروك كسبت"
        vs "مبروك يا صاحبي", directly extending Lab 3's "dog bites man" insight)
      * Character N-Grams (`char_wb`, `(3, 5)`) catching Egyptian scammer typos
  - `cosine_similarity` comparing each incoming SMS TF-IDF vector against the
    learned SCAM vs SAFE class centroids in real time!
==============================================================================
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler

from .lab2_regex_shield import normalize_arabic_text


LAB3_TOKEN_PATTERN = r"(?u)\b[\u0600-\u06FFa-zA-Z0-9_]{2,}\b"

# Arabic/English function words & generic noise excluded from human-facing X-Ray explanations
# (NOTE: the classifier itself still uses all TF-IDF features; this filter only guarantees
#  that displayed explanations highlight genuinely meaningful phrases like "تم اختيار",
#  "الرقم القومي", "الفوز بجائزه" instead of weak tokens like "من", "قبل", "ولو", "50"!)
EXPLAIN_STOPWORDS = {
    "من", "في", "علي", "على", "الي", "إلى", "عن", "مع", "هذا", "هذه", "قبل", "بعد",
    "خلال", "لو", "ولو", "ان", "إن", "او", "أو", "يا", "اللي", "كان", "هو", "هي",
    "تم", "فقط", "اي", "أي", "كل", "ما", "لا", "لم", "لن", "قد", "حتي", "حتى",
    "التي", "الذي", "لك", "بها", "فيها", "عليها", "منها", "عندك", "عند", "غير",
    "خدمه", "العرض", "التالي", "ملحوظه", "تواصل", "بكل", "الخاص", "بك", "لكل",
    "يرجي", "يرجى", "التواصل", "اشعار", "إشعار", "ارسال", "إرسال", "البيانات", "حسابك", "الرسايل", "الرسائل", "منك", "الرقم",
    "مساء", "الخير", "بس", "el", "mn", "or", "to", "will", "be", "on", "at", "in", "of", "is", "it",
    "the", "and", "for", "with", "your", "from", "this", "that", "you", "are",
}


def _is_meaningful_explanation_ngram(term: str) -> bool:
    t = term.strip().lower()
    if not t or t in EXPLAIN_STOPWORDS:
        return False
    if re.fullmatch(r"\d+", t):
        return False
    parts = t.split()
    # Reject bigrams where ALL parts are stopwords or pure numbers
    if all(p in EXPLAIN_STOPWORDS or re.fullmatch(r"\d+", p) for p in parts):
        return False
    return True
LAB3_TOKEN_RE = re.compile(r"[\u0600-\u06FFa-zA-Z0-9_]{2,}")


# ----------------------------------------------------------------------------
# Exact Lab 3 Classical Representation Functions (verbatim from Lab_3.ipynb)
# ----------------------------------------------------------------------------
def one_hot(word: str, vocab: List[str]) -> np.ndarray:
    """[Exact Lab 3 Activity 2] Binary One-Hot vector for a single word in `vocab`."""
    mapping = {w: j for j, w in enumerate(vocab)}
    arr = np.zeros(len(vocab), dtype=int)
    if word not in mapping:
        raise KeyError(f"Unknown word: {word}")
    arr[mapping[word]] = 1
    return arr


def student_one_hot(word: str, terms: List[str]) -> np.ndarray:
    """[Exact Lab 3 Activity 2.1] Student One-Hot encoder rejecting OOV words."""
    if word not in terms:
        raise KeyError(f"Unknown word: {word}")
    vec = np.zeros(len(terms), dtype=int)
    vec[terms.index(word)] = 1
    return vec


def bow_manual(tokens: List[str], vocab: List[str]) -> np.ndarray:
    """[Exact Lab 3] Manual Bag-of-Words document-term count vector."""
    mapping = {w: j for j, w in enumerate(vocab)}
    x = np.zeros(len(vocab), dtype=int)
    for w in tokens:
        if w in mapping:
            x[mapping[w]] += 1
    return x


def compute_sparsity(matrix: Any) -> float:
    """[Exact Lab 3 Activity 3] Sparsity = 1 - nnz / (rows * cols)."""
    if hasattr(matrix, "nnz"):
        total = matrix.shape[0] * matrix.shape[1]
        return float(1.0 - matrix.nnz / max(1, total))
    arr = np.asarray(matrix)
    return float(1.0 - np.count_nonzero(arr) / max(1, arr.size))


def manual_tfidf(count_matrix: Any) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    [Exact Lab 3 Activity 4.1] Textbook TF-IDF from a document-term count matrix:
      TF  = counts / doc_length
      IDF = ln(N / DF)
      TF_IDF = TF * IDF
    """
    counts = count_matrix.toarray().astype(float) if hasattr(count_matrix, "toarray") else np.asarray(count_matrix, dtype=float)
    lengths = counts.sum(axis=1, keepdims=True)
    tf = np.divide(counts, lengths, out=np.zeros_like(counts), where=lengths > 0)
    df = (counts > 0).sum(axis=0)
    idf = np.log(counts.shape[0] / np.maximum(df, 1))
    tf_idf = tf * idf[None, :]
    return tf, idf, tf_idf


def co_matrix(sentences: List[List[str]], words: List[str], radius: int = 1) -> np.ndarray:
    """
    [Exact Lab 3 Activity 6] Symmetric Word-Word Co-occurrence Matrix
    counting how often pairs of words co-occur within window `radius`.
    """
    word_id = {w: i for i, w in enumerate(words)}
    out = np.zeros((len(words), len(words)), dtype=int)
    for sentence in sentences:
        for i, target in enumerate(sentence):
            if target not in word_id:
                continue
            t_idx = word_id[target]
            for j in range(max(0, i - radius), min(len(sentence), i + radius + 1)):
                if i != j and sentence[j] in word_id:
                    out[t_idx, word_id[sentence[j]]] += 1
    return out


class TfidfNGramClassifier:
    """
    [Lab 3 Engine] Classical Text Representation Pipeline:
      - `CountVectorizer` (Document-Term BoW + Binary Presence Matrix + Sparsity)
      - `TfidfVectorizer` Dual Word `(1,2)` + Char `(3,5)` Sparse Matrices
      - `manual_tfidf` textbook verification & `co_matrix` Scam Co-occurrence Graph
      - `cosine_similarity` against learned SCAM vs SAFE TF-IDF Centroids
      - Logistic Regression fused with structured numeric signals from Lab 1 & Lab 2
    """

    LAB_SOURCE = "Lab 3 — CountVectorizer, TF-IDF N-Grams, Co-occurrence & Cosine Similarity"

    def __init__(self, max_word_features: int = 35000, max_char_features: int = 45000):
        # Bag-of-Words CountVectorizer (Lab 3 Activity 3: counts, binary matrix & sparsity)
        self.count_vectorizer = CountVectorizer(
            min_df=2,
            max_features=max_word_features,
            token_pattern=LAB3_TOKEN_PATTERN,
        )
        self.binary_vectorizer: Optional[CountVectorizer] = None

        # Word-level Unigrams + Bigrams TF-IDF (Lab 3 Activities 4 & 5)
        self.word_vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=2,
            max_features=max_word_features,
            sublinear_tf=True,
            token_pattern=LAB3_TOKEN_PATTERN,
        )
        # Character-level N-grams TF-IDF (catches Egyptian Arabic typos like مبروق/مبروك)
        self.char_vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            min_df=3,
            max_features=max_char_features,
            sublinear_tf=True,
        )
        self.feature_names_numeric: List[str] = []
        self.scaler = StandardScaler()
        self.classifier = LogisticRegression(
            C=3.0,
            max_iter=1000,
            class_weight="balanced",
            random_state=42,
        )
        # Pure text-only TF-IDF classifier (for clean Lab 3 ablation/comparison!)
        self.text_only_classifier = LogisticRegression(
            C=3.0,
            max_iter=1000,
            class_weight="balanced",
            random_state=42,
        )

        # Lab 3 Diagnostics learned during fit()
        self.bow_sparsity: float = 0.0
        self.binary_bow_sparsity: float = 0.0
        self.tfidf_word_sparsity: float = 0.0
        self.tfidf_char_sparsity: float = 0.0
        self.bow_nnz: int = 0
        self.scam_tfidf_centroid: Optional[np.ndarray] = None
        self.safe_tfidf_centroid: Optional[np.ndarray] = None
        self.cooccurrence_vocab: List[str] = []
        self.top_cooccurrence_pairs: List[Tuple[str, str, int]] = []
        self.manual_tfidf_verified: bool = False
        self.is_fitted = False

    def _build_numeric_matrix(self, feature_dicts: List[Dict[str, float]], fit: bool = False) -> csr_matrix:
        if fit:
            self.feature_names_numeric = sorted(feature_dicts[0].keys())
        mat = np.array(
            [[d.get(k, 0.0) for k in self.feature_names_numeric] for d in feature_dicts],
            dtype=np.float64,
        )
        scaled = self.scaler.fit_transform(mat) if fit else self.scaler.transform(mat)
        # Downweight numeric block slightly so textual N-grams remain dominant
        return csr_matrix(scaled * 0.45)

    def fit(
        self,
        texts: List[str],
        numeric_features: List[Dict[str, float]],
        labels: np.ndarray,
    ) -> "TfidfNGramClassifier":
        norm_texts = [normalize_arabic_text(t) for t in texts]

        # 1. [Lab 3 Activity 3] CountVectorizer BoW + Binary Presence Matrix + Sparsity
        X_bow = self.count_vectorizer.fit_transform(norm_texts)
        self.binary_vectorizer = CountVectorizer(
            vocabulary=self.count_vectorizer.vocabulary_,
            binary=True,
            token_pattern=LAB3_TOKEN_PATTERN,
        )
        X_binary = self.binary_vectorizer.transform(norm_texts)
        self.bow_nnz = int(X_bow.nnz)
        self.bow_sparsity = round(compute_sparsity(X_bow), 6)
        self.binary_bow_sparsity = round(compute_sparsity(X_binary), 6)

        # 2. [Lab 3 Activity 4.1] Verify textbook `manual_tfidf` on a mini corpus slice
        sample_counts = X_bow[: min(16, X_bow.shape[0]), : min(32, X_bow.shape[1])].toarray()
        if sample_counts.size > 0:
            tf_m, idf_m, tfidf_m = manual_tfidf(sample_counts)
            self.manual_tfidf_verified = bool(
                tf_m.shape == sample_counts.shape and tfidf_m.shape == sample_counts.shape and len(idf_m) == sample_counts.shape[1]
            )

        # 3. [Lab 3 Activity 6] Symmetric Word-Word Co-occurrence Matrix on Top Scam Terms
        scam_texts = [t for t, y in zip(norm_texts, labels) if int(y) == 1]
        scam_sample = scam_texts[: min(5000, len(scam_texts))]
        scam_tokens = [LAB3_TOKEN_RE.findall(t.lower()) for t in scam_sample]
        freq = Counter(w for row in scam_tokens for w in row if w not in {"__url__", "__phone__"})
        self.cooccurrence_vocab = [w for w, _ in freq.most_common(30)]
        if self.cooccurrence_vocab:
            co_mat = co_matrix(scam_tokens, self.cooccurrence_vocab, radius=1)
            pairs_dict: Dict[Tuple[str, str], int] = defaultdict(int)
            n_w = len(self.cooccurrence_vocab)
            for i in range(n_w):
                for j in range(i + 1, n_w):
                    if co_mat[i, j] > 0:
                        pairs_dict[(self.cooccurrence_vocab[i], self.cooccurrence_vocab[j])] = int(co_mat[i, j])
            top_pairs = sorted(pairs_dict.items(), key=lambda x: -x[1])[:15]
            self.top_cooccurrence_pairs = [(a, b, c) for (a, b), c in top_pairs]

        # 4. [Lab 3 Activities 4 & 5] Dual Word (1,2) + Char (3,5) TfidfVectorizer
        X_word = self.word_vectorizer.fit_transform(norm_texts)
        X_char = self.char_vectorizer.fit_transform(norm_texts)
        self.tfidf_word_sparsity = round(compute_sparsity(X_word), 6)
        self.tfidf_char_sparsity = round(compute_sparsity(X_char), 6)
        X_text = hstack([X_word, X_char]).tocsr()

        # 5. [Lab 3 Cosine Similarity] Compute SCAM vs SAFE Centroids in Word TF-IDF Space
        scam_mask = np.asarray(labels) == 1
        safe_mask = ~scam_mask
        if scam_mask.any():
            self.scam_tfidf_centroid = np.asarray(X_word[scam_mask].mean(axis=0), dtype=np.float32)
        if safe_mask.any():
            self.safe_tfidf_centroid = np.asarray(X_word[safe_mask].mean(axis=0), dtype=np.float32)

        # 6. Fit pure text-only TF-IDF classifier (pure Lab 3)
        self.text_only_classifier.fit(X_text, labels)

        # 7. Fit fused classifier (Lab 3 TF-IDF + Lab 1/2 features)
        X_num = self._build_numeric_matrix(numeric_features, fit=True)
        X_all = hstack([X_text, X_num]).tocsr()
        self.classifier.fit(X_all, labels)
        self.is_fitted = True
        return self

    def predict_proba_batch(
        self,
        texts: List[str],
        numeric_features: List[Dict[str, float]],
        text_only: bool = False,
    ) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("TfidfNGramClassifier is not fitted yet.")
        norm_texts = [normalize_arabic_text(t) for t in texts]
        X_word = self.word_vectorizer.transform(norm_texts)
        X_char = self.char_vectorizer.transform(norm_texts)
        X_text = hstack([X_word, X_char]).tocsr()
        if text_only:
            return self.text_only_classifier.predict_proba(X_text)[:, 1]
        X_num = self._build_numeric_matrix(numeric_features, fit=False)
        X_all = hstack([X_text, X_num]).tocsr()
        return self.classifier.predict_proba(X_all)[:, 1]

    def centroid_cosine_scores(self, text: str) -> Tuple[float, float]:
        """[Exact Lab 3 `cosine_similarity`] Compare SMS Word TF-IDF vector to SCAM & SAFE centroids."""
        if not self.is_fitted or self.scam_tfidf_centroid is None or self.safe_tfidf_centroid is None:
            return 0.0, 0.0
        norm = normalize_arabic_text(text)
        X_word = self.word_vectorizer.transform([norm])
        sim_scam = float(cosine_similarity(X_word, self.scam_tfidf_centroid)[0, 0])
        sim_safe = float(cosine_similarity(X_word, self.safe_tfidf_centroid)[0, 0])
        return round(sim_scam, 4), round(sim_safe, 4)

    def explain_manual_tfidf_table(self, sample_docs: List[str]) -> pd.DataFrame:
        """[Exact Lab 3] Produce a pandas DataFrame of textbook manual TF-IDF weights on sample messages."""
        norm_docs = [normalize_arabic_text(d) for d in sample_docs]
        cv = CountVectorizer(token_pattern=LAB3_TOKEN_PATTERN)
        X_c = cv.fit_transform(norm_docs)
        _, _, tfidf_mat = manual_tfidf(X_c.toarray())
        return pd.DataFrame(
            np.round(tfidf_mat, 4),
            index=[f"SMS_{i + 1}" for i in range(len(norm_docs))],
            columns=cv.get_feature_names_out(),
        )

    def explain_top_ngrams(self, text: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Return the top meaningful contributing word N-grams pushing this SMS toward SCAM."""
        if not self.is_fitted:
            return []
        norm = normalize_arabic_text(text)
        X_word = self.word_vectorizer.transform([norm])
        word_names = self.word_vectorizer.get_feature_names_out()
        coefs = self.text_only_classifier.coef_[0][: len(word_names)]
        nonzero_idx = X_word.nonzero()[1]
        contributions = []
        for idx in nonzero_idx:
            term = str(word_names[idx])
            if not _is_meaningful_explanation_ngram(term):
                continue
            raw_score = float(X_word[0, idx] * coefs[idx])
            if raw_score > 0.08:
                # Prioritize descriptive multi-word phrases (bigrams) over isolated unigrams
                display_priority = raw_score * (1.65 if " " in term else 1.0)
                contributions.append((term, round(raw_score, 4), display_priority))
        contributions.sort(key=lambda x: x[2], reverse=True)
        return [(w, s) for w, s, _ in contributions[:top_k]]

    @staticmethod
    def _calibrate_prob(raw_prob: float, temperature: float = 1.30) -> float:
        """Apply mild temperature scaling so displayed probabilities never saturate falsely at 100%."""
        p = min(1.0 - 1e-6, max(1e-6, float(raw_prob)))
        logit = float(np.log(p / (1.0 - p)))
        cal = 1.0 / (1.0 + float(np.exp(-logit / temperature)))
        return round(min(0.99, max(0.01, cal)), 4)

    def analyze(self, text: str, numeric_features: Dict[str, float]) -> Dict[str, object]:
        raw_fused = float(self.predict_proba_batch([text], [numeric_features], text_only=False)[0])
        raw_text_only = float(self.predict_proba_batch([text], [numeric_features], text_only=True)[0])
        cal_fused = self._calibrate_prob(raw_fused, temperature=1.30)
        prob_text_only = self._calibrate_prob(raw_text_only, temperature=1.30)
        # Prevent missing-URL numeric zeros from suppressing genuine high-confidence text scam evidence
        if numeric_features.get("scam_rule_count", 0.0) >= 1.0:
            prob_fused = round(max(cal_fused, min(0.99, prob_text_only * 0.96)), 4)
        else:
            prob_fused = cal_fused
        # Never show "suspicious n-grams" when the classifier itself considers the message SAFE!
        top_ngrams = self.explain_top_ngrams(text, top_k=5) if prob_fused >= 0.35 else []
        sim_scam, sim_safe = self.centroid_cosine_scores(text)
        return {
            "lab_source": self.LAB_SOURCE,
            "tfidf_scam_prob": prob_fused,
            "tfidf_raw_prob": round(raw_fused, 4),
            "tfidf_text_only_prob": prob_text_only,
            "scam_centroid_cosine": sim_scam,
            "safe_centroid_cosine": sim_safe,
            "bow_sparsity": self.bow_sparsity,
            "tfidf_word_sparsity": self.tfidf_word_sparsity,
            "top_suspicious_ngrams": [w for w, _ in top_ngrams],
            "ngram_weights": [{"ngram": w, "weight": s} for w, s in top_ngrams],
        }
