"""
Public Real-World Arabic & Bilingual SMS Spam Dataset Fetcher
=============================================================
Downloads real, open-source datasets from GitHub / Hugging Face to augment
our massive Egyptian SMS Corpus:
  1. UCI / Kaggle Real SMS Spam Collection (5,572 real SMS messages - EN)
  2. Hugging Face `arbml/arabic_spam_ham_twitter` (Real Arabic Spam/Ham - AR)
  3. Hugging Face `Anwaarma/SpamDS` (Real Arabic Spam/Ham - AR)
  4. Hugging Face `sms_spam` / multilingual fallback mirrors

Saves normalized real data to:
  sms_shield_nlp/data/public_real_datasets.csv
"""

from __future__ import annotations

import ast
import io
import json
import urllib.request
from pathlib import Path
from typing import List
import pandas as pd


HEADERS = {"User-Agent": "SMS-Shield-AIE241/1.0"}


def fetch_bytes(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_uci_sms() -> pd.DataFrame:
    urls = [
        "https://raw.githubusercontent.com/mohitgupta-1O1/Kaggle-SMS-Spam-Collection-Dataset-/master/spam.csv",
        "https://raw.githubusercontent.com/AYUSHSURYAVANSHI/SMS-Spam-Collection-NLP-Project/main/spam.csv",
    ]
    for url in urls:
        try:
            raw = fetch_bytes(url, timeout=15)
            df = pd.read_csv(io.BytesIO(raw), encoding="latin-1")
            cols = list(df.columns)
            label_col, text_col = cols[0], cols[1]
            sub = df[[label_col, text_col]].dropna().copy()
            sub.columns = ["raw_label", "body"]
            sub["label"] = sub["raw_label"].astype(str).str.lower().str.strip().map({"spam": 1, "ham": 0})
            sub = sub.dropna(subset=["label"])
            sub["label"] = sub["label"].astype(int)
            sub["sender"] = sub["label"].map({1: "SPAM-SMS", 0: "CONTACT"})
            sub["category"] = sub["label"].map({1: "bilingual_sms_scam", 0: "safe_bilingual_sms"})
            sub["source"] = "uci_sms_spam_real"
            print(f"[OK] UCI Real SMS Spam Collection: {len(sub)} messages")
            return sub[["sender", "body", "label", "category", "source"]]
        except Exception as e:
            print(f"[WARN] Failed UCI mirror {url}: {e}")
    return pd.DataFrame()


def fetch_hf_parquet_dataset(repo_id: str, source_name: str, max_rows: int = 25000) -> pd.DataFrame:
    """Fetch parquet files from Hugging Face API cleanly using pandas/pyarrow if available."""
    try:
        api_url = f"https://huggingface.co/api/datasets/{repo_id}/parquet"
        meta = json.loads(fetch_bytes(api_url, timeout=15).decode("utf-8"))
        # Flatten parquet URLs
        parquet_urls: List[str] = []
        if isinstance(meta, dict):
            for cfg in meta.values():
                if isinstance(cfg, dict):
                    for split_urls in cfg.values():
                        if isinstance(split_urls, list):
                            parquet_urls.extend(split_urls)
                elif isinstance(cfg, list):
                    parquet_urls.extend(cfg)
        if not parquet_urls:
            print(f"[WARN] No parquet URLs found for {repo_id}")
            return pd.DataFrame()

        dfs = []
        total = 0
        for p_url in parquet_urls:
            raw = fetch_bytes(p_url, timeout=30)
            part = pd.read_parquet(io.BytesIO(raw))
            dfs.append(part)
            total += len(part)
            if total >= max_rows:
                break

        full = pd.concat(dfs, ignore_index=True).head(max_rows)
        print(f"[INFO] {repo_id} columns={list(full.columns)}, rows={len(full)}")

        # Special handler for single-column dict/CSV/TSV-in-string datasets like Anwaarma/SpamDS
        if list(full.columns) == ["train"]:
            parsed_rows = []
            for item in full["train"].dropna():
                if isinstance(item, dict):
                    d = item
                else:
                    s = str(item).strip()
                    if s.startswith("{") and s.endswith("}"):
                        try:
                            d = ast.literal_eval(s)
                        except Exception:
                            d = None
                    else:
                        d = None
                if isinstance(d, dict):
                    txt = d.get("Text") or d.get("text") or d.get("body") or ""
                    lbl = d.get("Label") or d.get("label") or ""
                    if txt and lbl != "":
                        parsed_rows.append((str(txt).strip(), str(lbl).strip()))
            if not parsed_rows:
                return pd.DataFrame()
            sub = pd.DataFrame(parsed_rows, columns=["body", "raw_label"])
        else:
            # Detect text and label columns heuristically
            cols_lower = {c.lower(): c for c in full.columns}
            text_col = None
            for cand in ["tweet_text", "cleaned_text", "text", "tweet", "message", "sms", "content", "body", "v2"]:
                if cand in cols_lower:
                    text_col = cols_lower[cand]
                    break
            if text_col is None:
                str_cols = [c for c in full.columns if full[c].dtype == "object" or str(full[c].dtype) == "string"]
                if str_cols:
                    text_col = max(str_cols, key=lambda c: full[c].astype(str).str.len().mean())

            label_col = None
            for cand in ["label", "class", "target", "spam", "is_spam", "category", "v1"]:
                if cand in cols_lower and cols_lower[cand] != text_col:
                    label_col = cols_lower[cand]
                    break
            if label_col is None:
                rem = [c for c in full.columns if c != text_col]
                if rem:
                    label_col = rem[-1]

            if not text_col or not label_col:
                print(f"[WARN] Could not map columns for {repo_id}")
                return pd.DataFrame()

            print(f"[INFO] {repo_id} using text={text_col}, label={label_col}, unique_labels={full[label_col].dropna().unique()[:10].tolist()}")
            sub = full[[text_col, label_col]].dropna().copy()
            sub.columns = ["body", "raw_label"]

        # Map labels flexibly (0/1 or spam/ham or ads/normal or Arabic spam/ham)
        def map_lbl(val):
            s = str(val).strip().lower()
            if s in ("1", "1.0", "spam", "scam", "ads", "true", "fraud", "سبام", "مزعج"):
                return 1
            if s in ("0", "0.0", "ham", "safe", "false", "normal", "عادي", "سليم", "not spam", "non-spam"):
                return 0
            return None

        sub["label"] = sub["raw_label"].map(map_lbl)
        sub = sub.dropna(subset=["label"])
        sub["label"] = sub["label"].astype(int)
        sub["body"] = sub["body"].astype(str).str.strip()
        sub = sub[sub["body"].str.len() >= 8]
        sub["sender"] = sub["label"].map({1: "AR-SPAM", 0: "AR-USER"})
        sub["category"] = sub["label"].map({1: "arabic_public_spam", 0: "safe_arabic_public"})
        sub["source"] = source_name
        print(f"[OK] {repo_id}: loaded {len(sub)} real Arabic labeled texts (spam={sub['label'].sum()}, ham={(sub['label']==0).sum()})")
        return sub[["sender", "body", "label", "category", "source"]]
    except Exception as e:
        print(f"[WARN] Could not load {repo_id}: {e}")
        return pd.DataFrame()


def main() -> None:
    out_path = Path(__file__).resolve().parent / "public_real_datasets.csv"
    parts = [
        fetch_uci_sms(),
        fetch_hf_parquet_dataset("arbml/arabic_spam_ham_twitter", "hf_arabic_spam_ham", max_rows=20000),
        fetch_hf_parquet_dataset("Anwaarma/SpamDS", "hf_anwaarma_spam", max_rows=20000),
    ]
    valid = [p for p in parts if not p.empty]
    if not valid:
        print("[WARN] No public datasets fetched.")
        return

    merged = pd.concat(valid, ignore_index=True).drop_duplicates(subset=["body"]).reset_index(drop=True)
    merged.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"\nSaved merged public real datasets ({len(merged)} rows) to: {out_path}")
    print(merged.groupby(["source", "label"]).size())


if __name__ == "__main__":
    main()
