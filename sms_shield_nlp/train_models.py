"""
Train, Benchmark & Save the 4-Lab Egyptian & Arabic SMS Fraud Detection Engine
==============================================================================
Trains on the 83,000+ merged corpus (Egyptian SMS + Real Hugging Face Arabic
Spam/Ham + Real UCI SMS Spam Collection) using exact libraries and methods
aligned 1:1 with Lab_1.ipynb, Lab_2.ipynb, Lab_3.ipynb, and Lab_4.ipynb.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from data.build_egyptian_dataset import build_dataset
from nlp_engine.fusion_engine import SMSShieldAnalyzer
from nlp_engine.lab1_inspector_ner import TextInspectorNER
from nlp_engine.lab2_regex_shield import RegexShield
from nlp_engine.lab3_tfidf_classifier import TfidfNGramClassifier
from nlp_engine.lab4_word2vec_sgns import NAMED_SCAM_CATEGORIES, Word2VecSGNSEngine


def evaluate_binary(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    cm = confusion_matrix(y_true, y_pred).tolist()
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "confusion_matrix": cm,
    }


def main() -> None:
    t0 = time.time()
    dataset_path = ROOT / "data" / "egyptian_sms_dataset.csv"
    if not dataset_path.exists():
        print("Dataset not found. Generating 83,000+ corpus...")
        df = build_dataset(dataset_path)
    else:
        df = pd.read_csv(dataset_path)

    df["body"] = df["body"].fillna("").astype(str)
    df["sender"] = df["sender"].fillna("").astype(str)
    if "source" not in df.columns:
        df["source"] = "egyptian_corpus"

    print(f"Loaded MASSIVE dataset: {len(df):,} unique messages")
    print("Sources:", df["source"].value_counts().to_dict())

    train_df, test_df = train_test_split(
        df,
        test_size=0.20,
        random_state=42,
        stratify=df["category"],
    )
    print(f"Train size: {len(train_df):,} | Held-out Test size: {len(test_df):,}")

    # ------------------------------------------------------------------
    # Extract Lab 1 & Lab 2 structured features for train & test
    # ------------------------------------------------------------------
    regex_shield = RegexShield()
    inspector_ner = TextInspectorNER()

    def extract_l1_l2(frame: pd.DataFrame):
        feats = []
        l2_scores = []
        l1_scores = []
        for row in frame.itertuples(index=False):
            r2 = regex_shield.analyze(body=row.body, sender=row.sender)
            r1 = inspector_ner.analyze(body=row.body, sender=row.sender, fast_batch=True)
            feats.append({**r2.numeric_features, **r1.numeric_features})
            l2_scores.append(r2.regex_risk_score)
            l1_scores.append(r1.inspector_risk_score)
        return feats, np.array(l2_scores), np.array(l1_scores)

    t_l12 = time.time()
    print(f"\n[Lab 1 & Lab 2] Extracting regex red-flags, stats, and NER features across {len(df):,} SMS...")
    X_train_num, _, _ = extract_l1_l2(train_df)
    X_test_num, test_l2_scores, test_l1_scores = extract_l1_l2(test_df)
    print(f"                Done in {time.time() - t_l12:.2f}s")

    train_texts = train_df["body"].tolist()
    test_texts = test_df["body"].tolist()
    y_train = train_df["label"].to_numpy()
    y_test = test_df["label"].to_numpy()
    train_cats = train_df["category"].astype(str).tolist()

    # ------------------------------------------------------------------
    # Train Lab 3: CountVectorizer + Dual Word (1,2) & Char (3,5) TF-IDF + Co-occurrence + Cosine
    # ------------------------------------------------------------------
    print("[Lab 3] Training CountVectorizer + Dual Word (1,2) & Char (3,5) TF-IDF + Co-occurrence...")
    t_l3 = time.time()
    tfidf_model = TfidfNGramClassifier(max_word_features=35000, max_char_features=45000)
    tfidf_model.fit(train_texts, X_train_num, y_train)
    print(
        f"        Done in {time.time() - t_l3:.2f}s | "
        f"Word vocab: {len(tfidf_model.word_vectorizer.vocabulary_):,} | "
        f"Char n-grams: {len(tfidf_model.char_vectorizer.vocabulary_):,}"
    )
    print(
        f"        Lab 3 BoW Sparsity: {tfidf_model.bow_sparsity:.6f} (nnz={tfidf_model.bow_nnz:,}) | "
        f"manual_tfidf verified: {tfidf_model.manual_tfidf_verified}"
    )
    print(f"        Lab 3 Top Scam Co-occurrence Pairs (co_matrix r=1): {tfidf_model.top_cooccurrence_pairs[:5]}")

    # ------------------------------------------------------------------
    # Train Lab 4: Pure-NumPy Word2Vec SGNS (64-dim, exact Lab 4 functions)
    # ------------------------------------------------------------------
    print("[Lab 4] Training Pure-NumPy Word2Vec SGNS (64-dim, context_words r=2, k=4, sgns_loss)...")
    t_l4 = time.time()
    w2v_model = Word2VecSGNSEngine(
        vector_size=64,
        window_radius=2,
        neg_samples=4,
        epochs=8,
        min_count=5,
        max_vocab=18000,
    )
    w2v_model.fit(train_texts, y_train, train_cats)
    print(f"        Done in {time.time() - t_l4:.2f}s | SGNS Vocab: {len(w2v_model.vocabulary):,} words")

    print(f"\n[Lab 4] Learned Word2Vec SGNS Semantic Neighbors (from {len(df):,}-SMS Corpus):")
    for probe in ["مبروك", "بطاقتك", "فودافون", "شحنتك", "جائزه"]:
        nbrs = w2v_model.most_similar_words(probe, top_k=4)
        print(f"        {probe:<10} -> {nbrs}")

    # ------------------------------------------------------------------
    # Fast Vectorized Benchmark Comparison on Held-Out Test Set
    # ------------------------------------------------------------------
    p_l3_text = tfidf_model.predict_proba_batch(test_texts, X_test_num, text_only=True)
    p_l3_fused = tfidf_model.predict_proba_batch(test_texts, X_test_num, text_only=False)
    p_l4_w2v = w2v_model.predict_proba_batch(test_texts, allow_fuzzy=False)

    p_hybrid = np.clip(
        0.52 * p_l3_fused + 0.28 * p_l4_w2v + 0.20 * test_l2_scores + 0.20 * test_l1_scores,
        0.0,
        1.0,
    )

    pred_lab2 = (test_l2_scores >= 0.35).astype(int)
    pred_lab3_text = (p_l3_text >= 0.50).astype(int)
    pred_lab4_w2v = (p_l4_w2v >= 0.50).astype(int)
    pred_hybrid = (p_hybrid >= 0.50).astype(int)

    per_source_metrics = {}
    for src, grp_idx in test_df.groupby("source").groups.items():
        pos = test_df.index.get_indexer(grp_idx)
        per_source_metrics[str(src)] = {
            "test_samples": int(len(pos)),
            **evaluate_binary(y_test[pos], pred_hybrid[pos]),
        }

    # 5-Class Egyptian Scam Category accuracy (uses fast_batch=False? wait: run 300 full-pipeline messages for speed)
    analyzer = SMSShieldAnalyzer(tfidf_model=tfidf_model, w2v_model=w2v_model)
    named_scam_test = test_df[test_df["category"].isin(NAMED_SCAM_CATEGORIES)]
    sample_cat_test = named_scam_test.sample(min(500, len(named_scam_test)), random_state=42)
    cat_preds = [
        analyzer.analyze(body=r.body, sender=r.sender)["category_key"]
        for r in sample_cat_test.itertuples(index=False)
    ]
    cat_acc = round(float(accuracy_score(sample_cat_test["category"].tolist(), cat_preds)), 4)

    report = {
        "dataset_total": int(len(df)),
        "train_size": int(len(train_df)),
        "test_size": int(len(test_df)),
        "sources": {str(k): int(v) for k, v in df["source"].value_counts().items()},
        "vocab_sizes": {
            "lab3_bow_vocab": int(len(tfidf_model.count_vectorizer.vocabulary_)),
            "lab3_word_ngrams": int(len(tfidf_model.word_vectorizer.vocabulary_)),
            "lab3_char_ngrams": int(len(tfidf_model.char_vectorizer.vocabulary_)),
            "lab4_word2vec_vocab": int(len(w2v_model.vocabulary)),
        },
        "lab_diagnostics": {
            "lab3_bow_sparsity": tfidf_model.bow_sparsity,
            "lab3_tfidf_word_sparsity": tfidf_model.tfidf_word_sparsity,
            "lab3_manual_tfidf_verified": tfidf_model.manual_tfidf_verified,
            "lab3_top_cooccurrence_pairs": [
                {"w1": a, "w2": b, "count": c} for a, b, c in tfidf_model.top_cooccurrence_pairs[:10]
            ],
            "lab4_sgns_epoch_losses": w2v_model.epoch_losses,
        },
        "benchmark_comparison": {
            "Lab_2_Regex_Only": evaluate_binary(y_test, pred_lab2),
            "Lab_3_TFIDF_NGrams_Only": evaluate_binary(y_test, pred_lab3_text),
            "Lab_4_Word2Vec_SGNS_Only": evaluate_binary(y_test, pred_lab4_w2v),
            "Full_4_Lab_Hybrid_Engine": evaluate_binary(y_test, pred_hybrid),
        },
        "per_source_test_performance": per_source_metrics,
        "scam_category_5class_accuracy": cat_acc,
        "training_seconds": round(time.time() - t0, 2),
    }

    print("\n" + "=" * 76)
    print(f"ABLATION BENCHMARK ON HELD-OUT TEST SET ({len(test_df):,} REAL + EGYPTIAN MESSAGES)")
    print("=" * 76)
    print(f"{'Model / Lab Layer':<30} {'Acc':>8} {'Prec':>8} {'Rec':>8} {'F1':>8}")
    print("-" * 76)
    for name, m in report["benchmark_comparison"].items():
        print(f"{name:<30} {m['accuracy']:>8.4f} {m['precision']:>8.4f} {m['recall']:>8.4f} {m['f1_score']:>8.4f}")
    print("-" * 76)
    print("PER-SOURCE BREAKDOWN (Full 4-Lab Hybrid Engine):")
    for src, m in per_source_metrics.items():
        print(f"  {src:<26} (n={m['test_samples']:<5}) Acc={m['accuracy']:.4f} | Prec={m['precision']:.4f} | Rec={m['recall']:.4f} | F1={m['f1_score']:.4f}")
    print("-" * 76)
    print(f"5-Class Egyptian Scam Category Accuracy: {cat_acc:.4f}")
    print(f"Total Training & Evaluation Time: {report['training_seconds']}s")
    print("=" * 76)

    artifacts_dir = ROOT / "artifacts"
    analyzer.save(artifacts_dir)
    with open(artifacts_dir / "metrics_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"\nSaved 4-Lab aligned models & metrics report to: {artifacts_dir}")


if __name__ == "__main__":
    main()
