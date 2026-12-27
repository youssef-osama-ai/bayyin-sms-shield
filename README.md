# BAYYIN (بَيِّن) — See Through Every Message.

**Egyptian & Arabic SMS Fraud Detection System, Web Platform & Default-SMS Android App**  
*AIE241 — Natural Language Processing Final Project | Faculty of Computer Science & Engineering, Galala University*

> **Live Web Analyzer (Cloudflare Pages — Crimson UI):** `https://bayyin-shield.pages.dev`  
> **Live Cloud API (Cloudflare Edge v3.7 — `<15 ms`):** `https://bayyin-nlp-api.quran1.workers.dev/health`  
> **Main Interactive Lab-Style Notebook:** [`Bayyin_NLP_Project_AIE241.ipynb`](./Bayyin_NLP_Project_AIE241.ipynb)  
> **Deliverables Folder:** [`deliverables/`](./deliverables/) (`Bayyin_Technical_Report_AIE241_Official.docx`, `Bayyin_AIE241_Studio_Masterpiece.pptx`, `Individual_Discussion_Guide_AIE241.md`)

---

## 1. Project Overview & 1:1 Alignment with AIE241 Course Labs

**BAYYIN** protects Egyptian smartphone users from financial smishing (bank impersonation, OTP theft, Vodafone Cash / InstaPay transfer scams, fake delivery/customs fees, Franco-Arabic lures, and calm form phishing) while guaranteeing **0% false positives** on legitimate bank OTPs, security advisories, and personal chats. Every NLP stage directly implements the exact libraries, functions, and mathematical methods from **Labs 1–4**, reinforced by a **Stage-5 Context, Negation, Quotation & Advisory-Hijack Guard**:

| Stage | Course Lab | Code Module | Exact Libraries & Functions Implemented | Role in System |
|---|---|---|---|---|
| **Lab 1** | `Lab_1.ipynb` | [`sms_shield_nlp/nlp_engine/lab1_inspector_ner.py`](./sms_shield_nlp/nlp_engine/lab1_inspector_ner.py) | `nltk` (`word_tokenize`, `sent_tokenize`), `spacy` (`en_core_web_sm`, `spacy.blank("ar")` + `EntityRuler`, `spacy.explain`, `token.pos_`, `doc.ents`), `mini_nlp_inspector()` | Linguistic stats, POS/NER inspection, separated Bank/Wallet/Telecom ORG extraction (incl. NBE, CIB, Banque Misr, Banque du Caire, CBE, QNB, Vodafone/Orange/Etisalat Cash, InstaPay), and **Sender + Domain-vs-Brand Impersonation Detection** |
| **Lab 2** | `Lab_2.ipynb` | [`sms_shield_nlp/nlp_engine/lab2_regex_shield.py`](./sms_shield_nlp/nlp_engine/lab2_regex_shield.py) | `re` (`findall`, `search`, `match`, `sub`, `split`, `finditer`), `Counter`, `show()`, `regex_tokenize()` (v4), `extract_structured_info()` | Arabic normalization (`أإآ->ا`, `ة->ه`, spaced-letter de-obfuscation, elongation collapse preserving `50000`), URL domain forensics, Egyptian phone regex `01[0125]\d{8}`, OTP extractor (excluding `19xxx`/`16xxx` hotlines), UI danger span highlighter |
| **Lab 3** | `Lab_3.ipynb` | [`sms_shield_nlp/nlp_engine/lab3_tfidf_classifier.py`](./sms_shield_nlp/nlp_engine/lab3_tfidf_classifier.py) | `CountVectorizer` (`binary=True`), `TfidfVectorizer` (Word `(1,2)` + Char `(3,5)`), `cosine_similarity`, `one_hot()`, `bow_manual()`, `manual_tfidf()`, `co_matrix()` | Preserves phrase order (`مبروك كسبت` vs `مبروك يا صاحبي`), catches Egyptian typos (`مبروق`, `فودفون`), stopword-filtered n-gram explanations, SCAM/SAFE centroid cosines, temperature calibration (`T=1.30`) |
| **Lab 4** | `Lab_4.ipynb` | [`sms_shield_nlp/nlp_engine/lab4_word2vec_sgns.py`](./sms_shield_nlp/nlp_engine/lab4_word2vec_sgns.py) | Pure-NumPy `one_hot()`, `bag_of_words()`, `context_words()`, `new_vectors()`, `softmax()`, `sigmoid()`, `sgns_loss()`, `sgns_step()`, `train_sgns()` | 64-dim Word2Vec SGNS (`sgns_loss`: `1.6353 -> 0.7412`), temperature calibration (`T=1.45`), and 5-class Egyptian scam category classifier |
| **Stage 5 & Fusion** | Combined | [`sms_shield_nlp/nlp_engine/fusion_engine.py`](./sms_shield_nlp/nlp_engine/fusion_engine.py) | Exact **100%-Sum Weighted Ensemble** (`15% NER + 25% Regex + 40% TF-IDF + 20% Word2Vec`) + Auditable Context Overrides | Clause-level **Negation Detection**, **Quotation/Reported-Speech Awareness** (`"..."`, `'...'`, `«...»`), **Calm Phishing CTA**, **Advisory Hijack Detection**, and full mathematical decision transparency |

---

## 2. Repository Structure

```text
project/
├── Bayyin_NLP_Project_AIE241.ipynb                      # ★ Master Lab-style executed project notebook
├── README.md                                            # This repository guide
├── Bayyin_v1.0.apk                                      # Release Android Default-SMS app (18.55 MB, arm64)
├── Lab_1.ipynb ... Lab_4.ipynb                          # Original AIE241 course laboratory notebooks
├── deliverables/
│   ├── Bayyin_Technical_Report_AIE241_Official.docx     # Full AIE241 Technical Report (synced to 96k/v3.7)
│   ├── Bayyin_AIE241_Studio_Masterpiece.pptx            # 16-slide Widescreen Presentation (synced to 96k/v3.7)
│   └── Individual_Discussion_Guide_AIE241.md            # 8-mark Individual Discussion Prep & Rehearsal Guide
├── sms_shield_nlp/                                      # ★ Complete Python 4-Lab + Stage-5 NLP Engine & FastAPI
│   ├── requirements.txt                                 # Exact Python dependencies
│   ├── data/
│   │   ├── fetch_public_datasets.py                     # Downloads real HF Arabic + UCI SMS datasets
│   │   ├── build_egyptian_dataset.py                    # Builds & merges 96,057 unique SMS corpus
│   │   └── egyptian_sms_dataset.csv                     # Full merged corpus (rebuildable via scripts)
│   ├── nlp_engine/                                      # Lab 1, Lab 2, Lab 3, Lab 4 & Fusion modules
│   ├── api/main.py                                      # FastAPI REST backend (/api/v1/analyze, /docs)
│   ├── artifacts/                                       # Trained .joblib models + metrics_report.json & rubric_experiments.json
│   ├── train_models.py                                  # End-to-end 96k training & ablation benchmark
│   ├── run_rubric_experiments.py                        # Leakage audit, controlled comparison & error analysis
│   ├── test_suite.py                                    # 4-Lab fidelity checks + 8 unseen SMS + FastAPI tests
│   └── export_edge_model.py                             # Exports 876.0 KB compact weights for Cloudflare Edge
├── bayyin_worker/                                       # Cloudflare Workers global edge API v3.7
├── bayyin_web/                                          # Live Arabic RTL Web SMS Analyzer (Crimson UI, Cloudflare Pages)
└── sms_shield_app/                                      # Flutter + Kotlin Android Default-SMS Replacement App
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
| **Dataset Split** | `80%` Train (`76,845`) / `20%` Held-Out Test (`19,212`), `stratify=category`, `random_state=42`, **`0` exact text overlap** |
| **Lab 3 Word TF-IDF** | `ngram_range=(1, 2)`, `min_df=2`, `max_features=35000`, `sublinear_tf=True` |
| **Lab 3 Char TF-IDF** | `analyzer="char_wb"`, `ngram_range=(3, 5)`, `min_df=3`, `max_features=45000`, `sublinear_tf=True` |
| **Lab 3 Classifier** | `LogisticRegression(C=3.0, max_iter=1000, class_weight="balanced", random_state=42)`, Calibration `T=1.30` |
| **Lab 4 Word2Vec SGNS** | `vector_size=64`, `window_radius=2`, `neg_samples=4`, `epochs=8`, `learning_rate=0.05`, `min_count=5`, `T=1.45` |
| **Fusion Weights** | Exact 100% Sum: `0.15×Lab1 + 0.25×Lab2 + 0.40×Lab3 + 0.20×Lab4` + Auditable Stage-5 Overrides |
| **Status Thresholds** | `SCAM >= 75%` (RED, links locked), `SUSPICIOUS 40–74%` (AMBER), `OTP < 40%` (BLUE), `SAFE < 40%` (GREEN) |

---

## 4. Dataset Access & Reproduction Instructions

The merged corpus (**`96,057`** unique messages: `48,747` SAFE / `47,310` SCAM) combines:
1. **Real Public Arabic & English Datasets (`23,007` unique SMS):**
   - `arbml/arabic_spam_ham_twitter` (Hugging Face — `12,955` unique)
   - `Anwaarma/SpamDS` (Hugging Face — `4,881` unique)
   - UCI SMS Spam Collection (`5,147` unique)
2. **Egyptian Arabic, MSA & Franco-Arabic SMS Corpus (`73,074` unique SMS):** 5 scam types (`wallet_fraud`, `bank_impersonation`, `fake_prize`, `phishing_delivery`, `fake_job_investment`) + safe contrast categories (`safe_official`, `safe_hard_ham`, `safe_personal`, `safe_otp`, anti-phishing advisories with hotlines, quoted scam warnings, and clinic/appointment messages).

To rebuild the full dataset, retrain all models, and reproduce all rubric experiments from scratch:
```bash
python sms_shield_nlp/data/fetch_public_datasets.py
python sms_shield_nlp/data/build_egyptian_dataset.py
python sms_shield_nlp/train_models.py
python sms_shield_nlp/run_rubric_experiments.py
```

---

## 5. Quick Start — Run One Example & Expected Output

```bash
# Run full 4-Lab fidelity & unseen SMS test suite
python sms_shield_nlp/test_suite.py

# Run a single live SMS example from the terminal
python -c "import sys; sys.path.insert(0, 'sms_shield_nlp'); from pathlib import Path; from nlp_engine.fusion_engine import SMSShieldAnalyzer; eng = SMSShieldAnalyzer.load(Path('sms_shield_nlp/artifacts')); res = eng.analyze(sender='01122334455', body='عميل البنك الأهلي العزيز تم إيقاف بطاقتك البنكية مؤقتاً، حدث بياناتك عبر cib-verify-eg.top/login وأدخل CVV'); print('STATUS:', res['status'], '| RISK:', res['risk_score'], '% | CATEGORY:', res['category_ar'], '| LINKS LOCKED:', res['disable_links'])"
```

### Expected Output
```text
STATUS: SCAM | RISK: 92 % | CATEGORY: انتحال بنكي وتحديث بيانات | LINKS LOCKED: True
```

---

## 6. Benchmark Results (19,212 Held-Out Test Messages)

| Model / Layer | Accuracy | Precision | Recall | Scam F1 |
|---|---:|---:|---:|---:|
| Majority-Class Baseline | 50.75% | 0.00% | 0.00% | 0.00% *(Macro-F1: 33.66%)* |
| Lab 2 Only — Regex Shield | 92.22% | 97.20% | 86.69% | 91.65% |
| Lab 4 Only — Pure-NumPy Word2Vec SGNS (64-dim) | 98.71% | 99.03% | 98.34% | 98.68% |
| Lab 3 Only — Dual Word `(1,2)` + Char `(3,5)` TF-IDF | 99.70% | 100.00% | 99.40% | 99.70% |
| **Full 4-Lab Hybrid Engine (Lab 1+2+3+4)** | **99.53%** | **100.00%** | **99.04%** | **99.52%** |

### Per-Source Real-World Generalization & Multi-Agent Live Red-Team Audits
- **Per-Source Held-Out Test (`0` False Positives across all sources):**
  - `egyptian_corpus` (`n=14,616`): **100.00%** Acc | **100.00%** Prec | **100.00%** F1
  - `uci_sms_spam_real` (`n=1,029`): **98.45%** Acc | **100.00%** Prec | **93.33%** F1
  - `hf_arabic_spam_ham` (`n=2,588`): **98.18%** Acc | **100.00%** Prec | **93.52%** F1
  - `hf_anwaarma_spam` (`n=979`): **97.14%** Acc | **100.00%** Prec | **87.04%** F1
- **Independent Multi-Agent Adversarial Audits on Live Edge API (`v3.7`):**
  - 10-Case Adversarial Suite: **10 / 10 (100%)**
  - 30-Case Mixed Batch 1 (15 Scam + 15 Safe): **30 / 30 (100%)**
  - 30-Case Unseen Batch 2 (Fawry, ValU, Bosta, Talabat, BDC, CBE, QNB): **30 / 30 (100%)**
  - **Combined Independent Live Audit Score: `70 / 70` (`100.0%`, `0` False Positives, `0` False Negatives)**
