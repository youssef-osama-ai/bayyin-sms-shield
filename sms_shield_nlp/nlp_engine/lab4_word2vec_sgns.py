"""
==============================================================================
MODULE 4: STATIC WORD EMBEDDINGS — WORD2VEC (CBOW, SKIP-GRAM & SCALED SGNS)
==============================================================================
[USED FROM: Lab 4 — Static Word Embeddings (Lab_4.ipynb)]
Exact libraries, functions, and concepts applied directly from Lab 4:
  - Libraries: `numpy`, `pandas`
  - Exact Lab 4 functions implemented verbatim:
      * `one_hot(word, word_to_id)` — binary indicator vector
      * `bag_of_words(sentence_tokens, word_to_id)` — sentence count vector
      * `context_words(sentence_tokens, center_position, radius=1)` — symmetric window
      * `new_vectors(vocab_size, vector_size, seed=42)` — paired `(input_vectors, output_vectors)`
      * `softmax(scores)` — stabilized full-vocabulary probability distribution
      * `train_full_softmax(examples, ...)` — exact CBOW & Skip-gram full-softmax trainer
      * `sigmoid(scores)` — numerically stable `exp(-logaddexp(0, -scores))`
      * `sgns_loss(scores, labels)` — exact `logaddexp(0, (1 - 2*labels) * scores).sum()`
      * `sgns_step(input_vectors, output_vectors, center_id, positive_id, noise_ids, ...)`
      * `train_sgns(positive_pairs, ...)` — exact Lab 4 classroom SGNS trainer
  - Production Scale (`Word2VecSGNSEngine`):
      * Uses `new_vectors`, `context_words`, `sigmoid`, `sgns_loss`, and `np.add.at`
        with Mikolov frequent-word subsampling & vectorized mini-batches (B=1024)
        to train 64-dim embeddings across 83,000+ SMS while logging real SGNS loss!
      * Retains `static_embeddings = input_vectors.copy()` lookup table + supports
        `softmax` CBOW & Skip-gram next-word probability inspection!
      * Fast Inverted-Trigram OOV Fallback for Egyptian typos (e.g. "مبروق")
      * TF-IDF-weighted Dense Sentence Embedding + 5-Class Egyptian Scam Category Matcher.
==============================================================================
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from .lab2_regex_shield import normalize_arabic_text


TOKEN_RE = re.compile(r"[\u0600-\u06FFa-zA-Z0-9_]{2,}")

CATEGORY_LABELS_AR: Dict[str, str] = {
    "fake_prize": "جوائز ومسابقات وهمية",
    "bank_impersonation": "انتحال بنكي وتحديث بيانات",
    "wallet_fraud": "احتيال محافظ إلكترونية (فودافون كاش / إنستاباي)",
    "phishing_delivery": "روابط تصيد وشحن / خدمات وهمية",
    "fake_job_investment": "وظائف واستثمار وهمي",
}

NAMED_SCAM_CATEGORIES = set(CATEGORY_LABELS_AR.keys())


# ----------------------------------------------------------------------------
# Exact Lab 4 Core Functions (verbatim names, math & logic from Lab_4.ipynb)
# ----------------------------------------------------------------------------
def one_hot(word: str, word_to_id: Dict[str, int]) -> np.ndarray:
    """[Exact Lab 4] Single-word binary indicator vector."""
    vector = np.zeros(len(word_to_id), dtype=int)
    vector[word_to_id[word]] = 1
    return vector


def bag_of_words(sentence_tokens: Sequence[str], word_to_id: Dict[str, int]) -> np.ndarray:
    """[Exact Lab 4] Sentence bag-of-words count vector."""
    counts = np.zeros(len(word_to_id), dtype=int)
    for word in sentence_tokens:
        if word in word_to_id:
            counts[word_to_id[word]] += 1
    return counts


def context_words(sentence_tokens: Sequence, center_position: int, radius: int = 1) -> list:
    """[Exact Lab 4] Return symmetric context window tokens excluding `center_position`."""
    left = max(0, center_position - radius)
    right = min(len(sentence_tokens), center_position + radius + 1)
    return [sentence_tokens[p] for p in range(left, right) if p != center_position]


def new_vectors(
    vocab_size: int,
    vector_size: int = 8,
    seed: int = 42,
    std: float = 0.1,
    dtype: np.dtype = np.float64,
) -> Tuple[np.ndarray, np.ndarray]:
    """[Exact Lab 4] Initialize paired `(input_vectors, output_vectors)` lookup tables."""
    rng = np.random.default_rng(seed)
    shape = (vocab_size, vector_size)
    return (
        rng.normal(0.0, std, shape).astype(dtype),
        rng.normal(0.0, std, shape).astype(dtype),
    )


def softmax(scores: np.ndarray) -> np.ndarray:
    """[Exact Lab 4] Numerically stabilized softmax over vocabulary scores."""
    s = np.asarray(scores, dtype=np.float64)
    weights = np.exp(s - s.max())
    return weights / weights.sum()


def train_full_softmax(
    examples: Sequence[Tuple[Sequence[int], int]],
    vocab_size: int,
    vector_size: int = 8,
    epochs: int = 180,
    learning_rate: float = 0.08,
    seed: int = 42,
) -> Dict[str, np.ndarray]:
    """
    [Exact Lab 4] Full-softmax Word2Vec trainer supporting BOTH:
      - CBOW:      examples = [(context_ids, center_id), ...]
      - Skip-gram: examples = [([center_id], neighbor_id), ...]
    """
    input_vectors, output_vectors = new_vectors(vocab_size, vector_size, seed=seed)
    rng = np.random.default_rng(seed)
    for _ in range(epochs):
        for index in rng.permutation(len(examples)):
            input_ids, target_id = examples[index]
            hidden = input_vectors[list(input_ids)].mean(axis=0)
            probabilities = softmax(output_vectors @ hidden)

            # Increase the observed target's probability.
            score_errors = probabilities.copy()
            score_errors[target_id] -= 1.0
            hidden_gradient = output_vectors.T @ score_errors
            output_gradient = np.outer(score_errors, hidden)

            # Repeated input IDs each contribute to the update.
            np.add.at(
                input_vectors,
                list(input_ids),
                -learning_rate * hidden_gradient / len(input_ids),
            )
            output_vectors -= learning_rate * output_gradient
    return {"input_vectors": input_vectors, "output_vectors": output_vectors}


def sigmoid(scores: np.ndarray) -> np.ndarray:
    """[Exact Lab 4] Numerically stable sigmoid: exp(-logaddexp(0, -scores))."""
    x_clipped = np.clip(np.asarray(scores, dtype=np.float64), -20.0, 20.0)
    return np.exp(-np.logaddexp(0.0, -x_clipped))


def sgns_loss(scores: np.ndarray, labels: np.ndarray) -> float:
    """[Exact Lab 4] SGNS binary negative log-likelihood loss."""
    s = np.asarray(scores, dtype=np.float64)
    y = np.asarray(labels, dtype=np.float64)
    return float(np.logaddexp(0.0, (1.0 - 2.0 * y) * s).sum())


def sgns_step(
    input_vectors: np.ndarray,
    output_vectors: np.ndarray,
    center_id: int,
    positive_id: int,
    noise_ids: Sequence[int],
    learning_rate: float = 0.08,
) -> float:
    """
    [Exact Lab 4] Single Skip-gram with Negative Sampling (SGNS) update step.
    Updates ONLY `center_id`, `positive_id`, and the `k` `noise_ids` rows!
    """
    selected_ids = [positive_id] + list(noise_ids)
    labels = np.array([1] + [0] * len(noise_ids), dtype=np.float64)
    center_vector = input_vectors[center_id].copy()
    selected_outputs = output_vectors[selected_ids].copy()
    scores = selected_outputs @ center_vector
    errors = sigmoid(scores) - labels

    # Both gradients use the weights before the update.
    input_vectors[center_id] -= learning_rate * (selected_outputs.T @ errors)
    np.add.at(
        output_vectors,
        selected_ids,
        -learning_rate * np.outer(errors, center_vector),
    )
    return sgns_loss(scores, labels)


def train_sgns(
    positive_pairs: Sequence[Tuple[int, int]],
    vocab_size: int,
    vector_size: int = 8,
    epochs: int = 180,
    learning_rate: float = 0.08,
    noise_count: int = 2,
    seed: int = 42,
) -> Dict[str, object]:
    """[Exact Lab 4] Exact reproducible SGNS trainer matching Lab_4.ipynb."""
    input_vectors, output_vectors = new_vectors(vocab_size, vector_size, seed=seed)
    rng = np.random.default_rng(seed)
    training_rows = []
    for center_id, positive_id in positive_pairs:
        candidates = [i for i in range(vocab_size) if i not in {center_id, positive_id}]
        noise_ids = rng.choice(candidates, noise_count, replace=False).tolist()
        training_rows.append((center_id, positive_id, noise_ids))

    for _ in range(epochs):
        for index in rng.permutation(len(training_rows)):
            center_id, positive_id, noise_ids = training_rows[index]
            sgns_step(
                input_vectors,
                output_vectors,
                center_id,
                positive_id,
                noise_ids,
                learning_rate=learning_rate,
            )
    return {
        "input_vectors": input_vectors,
        "output_vectors": output_vectors,
        "training_rows": training_rows,
    }


def char_trigrams(word: str) -> set:
    padded = f"<{word}>"
    if len(padded) < 3:
        return {padded}
    return {padded[i : i + 3] for i in range(len(padded) - 2)}


class Word2VecSGNSEngine:
    """
    [Lab 4 Engine] Scalable Pure-NumPy Word2Vec SGNS model built directly on
    Lab 4's `context_words`, `new_vectors`, `sigmoid`, `sgns_loss`, `softmax`,
    and retained `static_embeddings` lookup table + Dense Sentence Classifier
    + 5-Class Scam Category Matcher.
    """

    LAB_SOURCE = "Lab 4 — Static Word Embeddings (Word2Vec SGNS + Context Windows)"

    def __init__(
        self,
        vector_size: int = 64,
        window_radius: int = 2,
        neg_samples: int = 4,
        epochs: int = 8,
        learning_rate: float = 0.05,
        min_count: int = 5,
        max_vocab: int = 18000,
        seed: int = 42,
    ):
        self.vector_size = vector_size
        self.window_radius = window_radius
        self.neg_samples = neg_samples
        self.epochs = epochs
        self.learning_rate = learning_rate
        self.min_count = min_count
        self.max_vocab = max_vocab
        self.seed = seed

        self.vocabulary: List[str] = []
        self.word_to_id: Dict[str, int] = {}
        self.idf_weights: Dict[str, float] = {}
        self.vocab_trigrams: Dict[str, set] = {}
        self.trigram_index: Dict[str, List[str]] = {}

        # Retained static word-vector lookup tables (Lab 4: `static_embeddings = input_vectors.copy()`)
        self.static_embeddings: Optional[np.ndarray] = None
        self.output_vectors: Optional[np.ndarray] = None
        self.embeddings: Optional[np.ndarray] = None
        self.normalized_embeddings: Optional[np.ndarray] = None
        self.epoch_losses: List[float] = []

        self.binary_classifier = LogisticRegression(
            C=1.0, max_iter=1000, class_weight="balanced", random_state=seed
        )
        self.category_classifier = LogisticRegression(
            C=2.5, max_iter=1000, class_weight="balanced", random_state=seed
        )
        self.category_centroids: Dict[str, np.ndarray] = {}
        self.is_fitted = False

    @staticmethod
    def tokenize(text: str) -> List[str]:
        norm = normalize_arabic_text(text).lower()
        return TOKEN_RE.findall(norm)

    def _build_vocabulary(self, tokenized_docs: List[List[str]]) -> np.ndarray:
        counts = Counter(w for doc in tokenized_docs for w in doc)
        filtered = [(w, c) for w, c in counts.items() if c >= self.min_count]
        filtered.sort(key=lambda x: (-x[1], x[0]))
        filtered = filtered[: self.max_vocab]

        self.vocabulary = [w for w, _ in filtered]
        self.word_to_id = {w: i for i, w in enumerate(self.vocabulary)}
        word_counts = np.array([c for _, c in filtered], dtype=np.float64)

        n_docs = len(tokenized_docs)
        df = Counter()
        for doc in tokenized_docs:
            for w in set(doc):
                if w in self.word_to_id:
                    df[w] += 1
        self.idf_weights = {
            w: float(np.log((1.0 + n_docs) / (1.0 + df[w])) + 1.0)
            for w in self.vocabulary
        }

        # Build fast inverted trigram index for O(1) typo lookup
        self.vocab_trigrams = {}
        tri_idx: Dict[str, List[str]] = defaultdict(list)
        for w in self.vocabulary:
            if len(w) >= 3:
                tris = char_trigrams(w)
                self.vocab_trigrams[w] = tris
                for t in tris:
                    if len(tri_idx[t]) < 80:
                        tri_idx[t].append(w)
        self.trigram_index = dict(tri_idx)
        return word_counts

    def _generate_skipgram_pairs(
        self,
        tokenized_docs: List[List[str]],
        word_counts: np.ndarray,
        rng: np.random.Generator,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Generate (center_id, context_id) pairs using Lab 4 `context_words` + Mikolov subsampling."""
        total_tokens = float(word_counts.sum())
        freqs = word_counts / max(1.0, total_tokens)
        keep_probs = np.minimum(1.0, np.sqrt(1e-4 / np.maximum(freqs, 1e-12)))

        centers: List[int] = []
        contexts: List[int] = []
        r = self.window_radius
        w2i = self.word_to_id

        for doc in tokenized_docs:
            raw_ids = [w2i[w] for w in doc if w in w2i]
            if len(raw_ids) < 2:
                continue
            rand_vals = rng.random(len(raw_ids))
            ids = [wid for wid, rv in zip(raw_ids, rand_vals) if rv <= keep_probs[wid]]
            if len(ids) < 2:
                ids = raw_ids
            for pos, c_id in enumerate(ids):
                # Uses exact Lab 4 `context_words(sentence_tokens, center_position, radius)`!
                for neighbor_id in context_words(ids, pos, radius=r):
                    centers.append(c_id)
                    contexts.append(neighbor_id)
        return np.array(centers, dtype=np.int32), np.array(contexts, dtype=np.int32)

    def _train_sgns(self, tokenized_docs: List[List[str]], word_counts: np.ndarray) -> None:
        vocab_size = len(self.vocabulary)
        rng = np.random.default_rng(self.seed)

        # Unigram^0.75 negative sampling pool
        noise_probs = np.power(word_counts, 0.75)
        noise_probs /= noise_probs.sum()
        noise_table = rng.choice(vocab_size, size=200000, replace=True, p=noise_probs).astype(np.int32)

        centers, positives = self._generate_skipgram_pairs(tokenized_docs, word_counts, rng)
        n_pairs = len(centers)
        print(f"        SGNS positive pairs (via Lab 4 context_words): {n_pairs:,} | Vocab: {vocab_size:,}")

        # Initialize using exact Lab 4 `new_vectors`
        W_in, W_out = new_vectors(
            vocab_size=vocab_size,
            vector_size=self.vector_size,
            seed=self.seed,
            std=0.08,
            dtype=np.float32,
        )

        self.epoch_losses = []
        batch_size = 1024
        for epoch in range(self.epochs):
            lr = np.float32(self.learning_rate * (1.0 - 0.75 * (epoch / max(1, self.epochs))))
            perm = rng.permutation(n_pairs)
            c_shuf = centers[perm]
            p_shuf = positives[perm]

            epoch_loss_sum = 0.0
            epoch_loss_pairs = 0

            for step_i, start in enumerate(range(0, n_pairs, batch_size)):
                end = min(start + batch_size, n_pairs)
                b_c = c_shuf[start:end]
                b_p = p_shuf[start:end]
                B = len(b_c)
                neg_idx = rng.integers(0, len(noise_table), size=(B, self.neg_samples))
                b_neg = noise_table[neg_idx]

                v_c = W_in[b_c]
                u_p = W_out[b_p]
                u_n = W_out[b_neg]

                s_pos = np.sum(v_c * u_p, axis=1)
                s_neg = np.einsum("bd,bkd->bk", v_c, u_n)

                # Track exact Lab 4 `sgns_loss` on sampled batches to monitor convergence
                if step_i % 64 == 0:
                    epoch_loss_sum += sgns_loss(s_pos, np.ones(B)) + sgns_loss(s_neg, np.zeros_like(s_neg))
                    epoch_loss_pairs += B

                err_pos = (sigmoid(s_pos) - 1.0).astype(np.float32)
                err_neg = sigmoid(s_neg).astype(np.float32)

                grad_c = err_pos[:, None] * u_p + np.einsum("bk,bkd->bd", err_neg, u_n)
                grad_p = err_pos[:, None] * v_c
                grad_n = err_neg[:, :, None] * v_c[:, None, :]

                np.add.at(W_in, b_c, -lr * grad_c)
                np.add.at(W_out, b_p, -lr * grad_p)
                np.add.at(W_out, b_neg.reshape(-1), -lr * grad_n.reshape(-1, self.vector_size))

            avg_loss = round(epoch_loss_sum / max(1, epoch_loss_pairs), 4)
            self.epoch_losses.append(avg_loss)

        print(f"        SGNS mean loss per epoch (Lab 4 sgns_loss): {self.epoch_losses[0]:.4f} -> {self.epoch_losses[-1]:.4f}")

        # Retain Lab 4 static lookup tables (`static_embeddings` + `output_vectors`)
        self.static_embeddings = W_in.copy()
        self.output_vectors = W_out.copy()
        self.embeddings = (W_in + 0.5 * W_out).astype(np.float32)
        norms = np.linalg.norm(self.embeddings, axis=1, keepdims=True) + 1e-8
        self.normalized_embeddings = self.embeddings / norms

    def predict_skipgram_neighbors(self, center_word: str, top_k: int = 5) -> pd.Series:
        """[Exact Lab 4 Skip-gram prediction] `softmax(output_vectors @ center_vector)`."""
        if self.static_embeddings is None or self.output_vectors is None:
            return pd.Series(dtype=float)
        norm_w = normalize_arabic_text(center_word).lower()
        idx = self.word_to_id.get(norm_w)
        if idx is None:
            return pd.Series(dtype=float)
        scores = self.output_vectors @ self.static_embeddings[idx]
        probs = softmax(scores)
        return pd.Series(probs, index=self.vocabulary, name="neighbor probability").nlargest(top_k)

    def predict_cbow_center(self, context_word_list: Sequence[str], top_k: int = 5) -> pd.Series:
        """[Exact Lab 4 CBOW prediction] `softmax(output_vectors @ context_mean)`."""
        if self.static_embeddings is None or self.output_vectors is None:
            return pd.Series(dtype=float)
        ids = [
            self.word_to_id[normalize_arabic_text(w).lower()]
            for w in context_word_list
            if normalize_arabic_text(w).lower() in self.word_to_id
        ]
        if not ids:
            return pd.Series(dtype=float)
        context_mean = self.static_embeddings[ids].mean(axis=0)
        probs = softmax(self.output_vectors @ context_mean)
        return pd.Series(probs, index=self.vocabulary, name="center probability").nlargest(top_k)

    def _lookup_word_vector(self, word: str, allow_fuzzy: bool = True) -> Tuple[Optional[np.ndarray], float]:
        if self.embeddings is None:
            return None, 0.0
        idx = self.word_to_id.get(word)
        if idx is not None:
            return self.embeddings[idx], self.idf_weights.get(word, 1.0)

        if allow_fuzzy and len(word) >= 3:
            q_tri = char_trigrams(word)
            cand_counts: Counter = Counter()
            for t in q_tri:
                for cand in self.trigram_index.get(t, ()):
                    cand_counts[cand] += 1
            if not cand_counts:
                return None, 0.0
            best_word = None
            best_sim = 0.0
            for cand, inter in cand_counts.most_common(12):
                c_tri = self.vocab_trigrams[cand]
                sim = inter / (len(q_tri) + len(c_tri) - inter)
                if sim > best_sim:
                    best_sim = sim
                    best_word = cand
            if best_word is not None and best_sim >= 0.45:
                return self.embeddings[self.word_to_id[best_word]], self.idf_weights.get(best_word, 1.0) * best_sim
        return None, 0.0

    def encode_sentence(self, text: str, allow_fuzzy: bool = True) -> np.ndarray:
        tokens = self.tokenize(text)
        vec = np.zeros(self.vector_size, dtype=np.float32)
        total_w = 0.0
        for tok in tokens:
            w_vec, weight = self._lookup_word_vector(tok, allow_fuzzy=allow_fuzzy)
            if w_vec is not None:
                vec += weight * w_vec
                total_w += weight
        if total_w > 0:
            vec /= total_w
        norm = np.linalg.norm(vec)
        if norm > 1e-8:
            vec = vec / norm
        return vec

    def encode_batch(self, texts: List[str], allow_fuzzy: bool = False) -> np.ndarray:
        return np.vstack([self.encode_sentence(t, allow_fuzzy=allow_fuzzy) for t in texts])

    def most_similar_words(self, word: str, top_k: int = 5) -> List[Tuple[str, float]]:
        if self.normalized_embeddings is None:
            return []
        norm_w = normalize_arabic_text(word).lower()
        idx = self.word_to_id.get(norm_w)
        if idx is None:
            return []
        sims = self.normalized_embeddings @ self.normalized_embeddings[idx]
        top_idx = np.argsort(-sims)
        out = []
        for i in top_idx:
            if i == idx:
                continue
            out.append((self.vocabulary[i], round(float(sims[i]), 3)))
            if len(out) >= top_k:
                break
        return out

    def fit(self, texts: List[str], labels: np.ndarray, categories: List[str]) -> "Word2VecSGNSEngine":
        tokenized_docs = [self.tokenize(t) for t in texts]
        word_counts = self._build_vocabulary(tokenized_docs)
        self._train_sgns(tokenized_docs, word_counts)

        # Fast exact-vocab encoding for large-scale training matrix
        X_dense = self.encode_batch(texts, allow_fuzzy=False)
        self.binary_classifier.fit(X_dense, labels)

        # Train 5-Class Scam Category Matcher strictly on the 5 named Egyptian scam categories
        named_idx = [i for i, c in enumerate(categories) if c in NAMED_SCAM_CATEGORIES]
        X_scam = X_dense[named_idx]
        y_scam_cat = [categories[i] for i in named_idx]
        self.category_classifier.fit(X_scam, y_scam_cat)

        self.category_centroids = {}
        for cat in sorted(NAMED_SCAM_CATEGORIES):
            cat_vecs = X_scam[[c == cat for c in y_scam_cat]]
            if len(cat_vecs) > 0:
                centroid = cat_vecs.mean(axis=0)
                centroid /= np.linalg.norm(centroid) + 1e-8
                self.category_centroids[cat] = centroid

        self.is_fitted = True
        return self

    def predict_proba_batch(self, texts: List[str], allow_fuzzy: bool = False) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Word2VecSGNSEngine is not fitted yet.")
        X_dense = self.encode_batch(texts, allow_fuzzy=allow_fuzzy)
        return self.binary_classifier.predict_proba(X_dense)[:, 1]

    def predict_scam_category(self, text: str) -> Tuple[str, str, float]:
        vec = self.encode_sentence(text, allow_fuzzy=True)
        cat_probs = self.category_classifier.predict_proba([vec])[0]
        best_idx = int(np.argmax(cat_probs))
        best_cat = str(self.category_classifier.classes_[best_idx])
        cos_sim = float(np.dot(vec, self.category_centroids.get(best_cat, vec)))
        return best_cat, CATEGORY_LABELS_AR.get(best_cat, "احتيال ونصب عام"), round(cos_sim, 4)

    @staticmethod
    def _calibrate_prob(raw_prob: float, temperature: float = 1.45) -> float:
        """Apply smooth temperature calibration to prevent false 0%/100% saturation."""
        p = min(1.0 - 1e-6, max(1e-6, float(raw_prob)))
        logit = float(np.log(p / (1.0 - p)))
        cal = 1.0 / (1.0 + float(np.exp(-logit / temperature)))
        return round(min(0.99, max(0.01, cal)), 4)

    def analyze(self, text: str) -> Dict[str, object]:
        vec = self.encode_sentence(text, allow_fuzzy=True)
        raw_prob = float(self.binary_classifier.predict_proba([vec])[0, 1])
        scam_prob = self._calibrate_prob(raw_prob, temperature=1.45)
        cat_key, cat_ar, cos_sim = self.predict_scam_category(text)
        # Do not attach an alarming scam category label when Lab 4 itself classifies the text as safe
        display_cat_ar = cat_ar if scam_prob >= 0.45 else "سياق لغوي طبيعي (آمن)"
        tokens = self.tokenize(text)
        center_sample = tokens[len(tokens) // 2] if tokens else ""
        ctx_sample = context_words(tokens, len(tokens) // 2, radius=self.window_radius) if tokens else []
        return {
            "lab_source": self.LAB_SOURCE,
            "embedding_scam_prob": scam_prob,
            "embedding_raw_prob": round(raw_prob, 4),
            "predicted_category_key": cat_key,
            "predicted_category_ar": display_cat_ar,
            "category_cosine_similarity": cos_sim,
            "vector_dim": self.vector_size,
            "context_window_sample": {"center": center_sample, "context": ctx_sample},
            "sgns_final_epoch_loss": self.epoch_losses[-1] if self.epoch_losses else None,
        }
