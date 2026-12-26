# BAYYIN (بَيِّن) — See Through Every Message.

**Egyptian & Arabic SMS Fraud Detection System & Default-SMS Android App**  
*AIE241 — Natural Language Processing Final Project | Faculty of Computer Science & Engineering, Galala University*

> **Live Web Analyzer (Cloudflare Pages):** `https://bayyin-shield.pages.dev`  
> **Live Cloud API (Cloudflare Edge — `<1 ms`):** `https://bayyin-nlp-api.quran1.workers.dev/health`  
> **Main Interactive Lab-Style Notebook:** [`Bayyin_NLP_Project_AIE241.ipynb`](./Bayyin_NLP_Project_AIE241.ipynb)  
> **Deliverables Folder:** [`deliverables/`](./deliverables/) (`Technical Report .docx`, `Presentation .pptx`, `Individual Discussion Guide .md`, `charts/`)

---

## 1. Project Overview & 1:1 Alignment with AIE241 Course Labs

**BAYYIN** protects Egyptian smartphone users from financial smishing (fake prizes, bank impersonation, Vodafone Cash / InstaPay transfer scams, fake delivery & job links) while guaranteeing **0% false positives** on legitimate bank OTPs and personal conversations. Every NLP stage directly implements the exact libraries, functions, and mathematical methods from **Labs 1–4**:

| Stage | Course Lab | Code Module | Exact Libraries & Functions Implemented | Role in System |
|---|---|---|---|---|
| **Lab 1** | `Lab_1.ipynb` | [`sms_shield_nlp/nlp_engine/lab1_inspector_ner.py`](./sms_shield_nlp/nlp_engine/lab1_inspector_ner.py) | `nltk` (`word_tokenize`, `sent_tokenize`), `spacy` (`en_core_web_sm`, `spacy.blank("ar")` + `EntityRuler`, `spacy.explain`, `token.pos_`, `token.tag_`, `doc.ents`), `mini_nlp_inspector()` | Linguistic stats, POS/NER inspection, Egyptian bank/wallet ORG extraction, and **Sender-vs-Entity Impersonation Detection** |
| **Lab 2** | `Lab_2.ipynb` | [`sms_shield_nlp/nlp_engine/lab2_regex_shield.py`](./sms_shield_nlp/nlp_engine/lab2_regex_shield.py) | `re` (`findall`, `search`, `match`, `sub`, `split`, `finditer`), `Counter`, `show()`, `regex_tokenize()` (v4), `extract_structured_info()` | Arabic normalization (`أإآ->ا`, `ة->ه`, `مبرووووك->مبروك` preserving digits `50000`), Egyptian phone regex `01[0125]\d{8}`, URL/OTP extraction, UI red highlight spans |
| **Lab 3** | `Lab_3.ipynb` | [`sms_shield_nlp/nlp_engine/lab3_tfidf_classifier.py`](./sms_shield_nlp/nlp_engine/lab3_tfidf_classifier.py) | `CountVectorizer` (`binary=True`, sparsity `0.999235`), `TfidfVectorizer` (Word `(1,2)` + Char `(3,5)`), `cosine_similarity`, `one_hot()`, `bow_manual()`, `manual_tfidf()`, `co_matrix()` | Preserves phrase order (`مبروك كسبت` vs `مبروك يا صاحبي`), catches typos (`مبروق`, `فودفون`), builds scam co-occurrence matrix & SCAM/SAFE centroid cosine scores |
| **Lab 4** | `Lab_4.ipynb` | [`sms_shield_nlp/nlp_engine/lab4_word2vec_sgns.py`](./sms_shield_nlp/nlp_engine/lab4_word2vec_sgns.py) | Pure-NumPy `one_hot()`, `bag_of_words()`, `context_words()`, `new_vectors()`, `softmax()`, `train_full_softmax()`, `sigmoid()`, `sgns_loss()`, `sgns_step()`, `train_sgns()`, `static_embeddings` | 64-dim Word2Vec SGNS trained on **1,307,146 context pairs** (`sgns_loss`: `1.7335 -> 0.7906`), fuzzy trigram OOV fallback, and 5-class Egyptian scam category classifier |
| **Fusion** | Combined | [`sms_shield_nlp/nlp_engine/fusion_engine.py`](./sms_shield_nlp/nlp_engine/fusion_engine.py) | Weighted Hybrid Ensemble + Precision Safety Overrides | Outputs `SAFE / OTP / SUSPICIOUS / SCAM`, `0–100%` risk score, `disable_links`, Arabic reasons, and per-lab telemetry |

---

## 2. Repository Structure

```text
project/
├── Bayyin_NLP_Project_AIE241.ipynb         # ★ Master Lab-style executed project notebook
├── README.md                               # This repository guide
├── Bayyin_v1.0.apk                         # Release Android Default-SMS app (18.55 MB, arm64)
├── Lab_1.ipynb ... Lab_4.ipynb             # Original AIE241 course laboratory notebooks
├── deliverables/
│   ├── Bayyin_Technical_Report_AIE241.docx # Full AIE241 Technical Report
│   ├── Bayyin_Presentation_AIE241.pptx     # 12-slide Widescreen Presentation
│   ├── Individual_Discussion_Guide_AIE241.md # 8-mark Individual Discussion Prep Guide
│   └── charts/                             # 4 publication-grade evaluation figures (PNG)
├── sms_shield_nlp/                         # ★ Complete Python 4-Lab NLP Engine & FastAPI
│   ├── requirements.txt                    # Exact Python dependencies
│   ├── data/
│   │   ├── fetch_public_datasets.py        # Downloads real HF Arabic + UCI SMS datasets
│   │   ├── build_egyptian_dataset.py       # Builds & merges 83,158 unique SMS corpus
│   │   └── egyptian_sms_dataset.csv        # Full merged corpus (rebuildable via scripts)
│   ├── nlp_engine/                         # Lab 1, Lab 2, Lab 3, Lab 4 & Fusion modules
│   ├── api/main.py                         # FastAPI REST backend (/api/v1/analyze, /docs)
│   ├── artifacts/                          # Trained .joblib models + metrics & rubric JSONs
│   ├── train_models.py                     # End-to-end 83k training & ablation benchmark
│   ├── run_rubric_experiments.py           # Leakage audit, controlled comparison & error analysis
│   ├── test_suite.py                       # 4-Lab fidelity checks + 8 unseen SMS + FastAPI tests
│   └── export_edge_model.py                # Exports 865.9 KB compact weights for Cloudflare Edge
├── bayyin_worker/                          # Cloudflare Workers global edge API (<1ms)
├── bayyin_web/                             # Live Arabic RTL Web SMS Analyzer (Cloudflare Pages)
└── sms_shield_app/                         # Flutter + Kotlin Android Default-SMS Replacement App
```

---

## 3. Environment Setup & Required Packages

**Python Version:** `3.10+` (verified on Python `3.14.0`).

```bash
# 1. Install all required Python NLP & API packages
python -m pip install -r sms_shield_nlp/requirements.txt

# 2. Download Lab 1 NLTK & spaCy models
python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"
python -m spacy download en_core_web_sm
```

### Model & Hyperparameter Configuration Summary
| Component | Key Configuration Settings |
|---|---|
| **Dataset Split** | `80%` Train (`66,526`) / `20%` Held-Out Test (`16,632`), `stratify=category`, `random_state=42` |
| **Lab 3 Word TF-IDF** | `ngram_range=(1, 2)`, `min_df=2`, `max_features=35000`, `sublinear_tf=True` |
| **Lab 3 Char TF-IDF** | `analyzer="char_wb"`, `ngram_range=(3, 5)`, `min_df=3`, `max_features=45000`, `sublinear_tf=True` |
| **Lab 3 Classifier** | `LogisticRegression(C=3.0, max_iter=1000, class_weight="balanced", random_state=42)` |
| **Lab 4 Word2Vec SGNS** | `vector_size=64`, `window_radius=2`, `neg_samples=4`, `epochs=8`, `learning_rate=0.05`, `min_count=5`, `batch_size=1024`, Mikolov subsampling `t=1e-4` |
| **Fusion Thresholds** | `SCAM >= 75%` (RED, links locked), `SUSPICIOUS 40–74%` (AMBER), `OTP < 40%` (BLUE), `SAFE < 40%` (GREEN) |

---

## 4. Dataset Access & Reproduction Instructions

The merged corpus (`83,158` unique messages) combines:
1. **Real Public Arabic & English Datasets (`23,007` unique SMS):**
   - `arbml/arabic_spam_ham_twitter` (Hugging Face — `12,955` unique)
   - `Anwaarma/SpamDS` (Hugging Face — `4,881` unique)
   - UCI SMS Spam Collection (`5,147` unique)
2. **Egyptian Arabic & Franco-Arabic SMS Corpus (`60,175` unique SMS):** 5 scam types (`bank_impersonation`, `fake_prize`, `wallet_fraud`, `phishing_delivery`, `fake_job_investment`) + 4 safe categories (`safe_personal`, `safe_otp`, `safe_official`, `safe_hard_ham`).

To rebuild the full dataset and retrain all models from scratch:
```bash
python sms_shield_nlp/data/fetch_public_datasets.py
python sms_shield_nlp/data/build_egyptian_dataset.py
python sms_shield_nlp/train_models.py
python sms_shield_nlp/run_rubric_experiments.py
```

---

## 5. Quick Start — Run One Example & Expected Output

### Step A: Run the Full 4-Lab Fidelity & Unseen SMS Test Suite
```bash
python sms_shield_nlp/test_suite.py
```

### Step B: Run a Single Live SMS Example from the Terminal
```bash
python -c "import sys; sys.path.insert(0, 'sms_shield_nlp'); from pathlib import Path; from nlp_engine.fusion_engine import SMSShieldAnalyzer; eng = SMSShieldAnalyzer.load(Path('sms_shield_nlp/artifacts')); res = eng.analyze(sender='01122334455', body='عميل البنك الأهلي العزيز تم إيقاف بطاقتك البنكية مؤقتاً، حدث بياناتك عبر cib-verify-eg.top/login وأدخل CVV'); print('STATUS:', res['status'], '| RISK:', res['risk_score'], '% | CATEGORY:', res['category_ar'], '| LINKS LOCKED:', res['disable_links'])"
```

### Expected Output
```text
STATUS: SCAM | RISK: 100 % | CATEGORY: انتحال بنكي وتحديث بيانات | LINKS LOCKED: True
```
- **Lab 1 (NLTK + spaCy NER):** `65.0%` — Impersonation detected (`01122334455` claiming `البنك الأهلي المصري`)
- **Lab 2 (Regex Shield):** `100.0%` — Rules `['sensitive_data_request', 'urgency_threat']` + URL `cib-verify-eg.top/login`
- **Lab 3 (TF-IDF N-Grams):** `100.0%` — `scam_centroid_cosine = 0.1651` vs `safe_centroid_cosine = 0.0597`
- **Lab 4 (Word2Vec SGNS):** `99.8%` — Category `انتحال بنكي وتحديث بيانات` (`cosine = 0.8372`)

### Step C: Run the Local FastAPI Server or Open the Master Notebook
```bash
# Option 1: Interactive Jupyter Notebook (Lab 1–4 walkthrough + live sandbox)
jupyter notebook Bayyin_NLP_Project_AIE241.ipynb

# Option 2: Local FastAPI Backend + Swagger UI (http://127.0.0.1:8000/docs)
cd sms_shield_nlp
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 6. Benchmark Results (16,632 Held-Out Test Messages)

| Model / Layer | Accuracy | Precision | Recall | Scam F1 |
|---|---:|---:|---:|---:|
| Majority-Class Baseline | 51.32% | 51.32% | 100.00% | 67.83% |
| Lab 2 Only — Regex Shield | 91.49% | 99.82% | 83.56% | 90.97% |
| Lab 4 Only — Pure-NumPy Word2Vec SGNS (64-dim) | 98.72% | 99.02% | 98.48% | 98.75% |
| Lab 3 Only — Dual Word `(1,2)` + Char `(3,5)` TF-IDF | 99.57% | 100.00% | 99.16% | 99.58% |
| **Full 4-Lab Hybrid Engine (Lab 1+2+3+4)** | **99.44%** | **100.00%** | **98.91%** | **99.45%** |

- **Per-Source Real-World Generalization:** `egyptian_corpus`: **100.00%** | `uci_sms_spam_real`: **98.15%** | `hf_anwaarma_spam`: **98.00%** | `hf_arabic_spam_ham`: **97.90%** (all with **100.00% Precision / 0 False Positives**).
- **5-Class Egyptian Scam Categorization Accuracy:** **96.80%**.
