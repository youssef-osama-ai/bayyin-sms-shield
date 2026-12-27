# AIE241 Individual Discussion Preparation Guide (8 Marks)
**Project:** BAYYIN (بَيِّن) — Egyptian & Arabic SMS Fraud Detection System  
**Engine Version:** v3.7 (`96,057` unique SMS | `19,212` held-out test | `99.53%` Acc | `100.00%` Precision | `70/70` Live Independent Audit)

This guide maps directly to the **4 Individual Discussion Assessment Areas (2 marks each = 8 marks)** in the official AIE241 Final Discussion Guide.

---

## Area 1: Your Contribution (2 Marks)
*"What did you contribute, and how did you check that it worked?"*

1. **Specific code & experiment to open:**
   - `sms_shield_nlp/nlp_engine/lab2_regex_shield.py` (Stage-5 Context, Negation, Quotation & Advisory-Hijack Guard + Arabic normalizer)
   - `sms_shield_nlp/nlp_engine/fusion_engine.py` (100%-sum weighted ensemble `0.15 + 0.25 + 0.40 + 0.20` + transparent `decision_math`)
   - `sms_shield_nlp/run_rubric_experiments.py` (leakage audit, controlled comparison, error analysis)
2. **How your contribution changed the project:**
   - Upgraded the system from a keyword-sensitive classifier into a context-aware 4-Lab + Stage-5 hybrid engine deployed identically on Python FastAPI, Cloudflare Edge Workers (`<15ms`), a live Web X-Ray analyzer (`bayyin-shield.pages.dev`), and a Flutter Android Default-SMS app (`Bayyin_v1.0.apk`).
3. **A real problem you encountered:**
   - **Problem A (Contextual Negation & Quotation False Positives):** Anti-phishing bank advisories like *"لا تشارك رقم البطاقة أو كود OTP — البنك لن يطلب منك"* and warnings quoting scam examples (*"انتشرت رسائل تقول 'تم إيقاف حسابك، أرسل OTP'"*) were initially misclassified as `SCAM 94%`.
   - **Problem B (Advisory Hijack False Negatives):** Phishing messages that start with a real security warning and end with *"يرجى مراجعة بيانات حسابكم عبر نموذج التحقق المرفق"* initially slipped through as `SAFE 15%`.
   - **Problem C (Hotline-as-OTP Bug):** Egyptian 5-digit bank hotlines (`19888`, `19623`) inside security advisories were extracted as `OTP` codes.
4. **How you tested & verified the fix:**
   - Added clause-level negation with contrastive pivots (`لكن / بس / however`), quotation span filtering (`"..."`, `'...'`, `«...»`), hotline exclusion (`19xxx/16xxx/15xxx`), and `ADVISORY_HIJACK` detection.
   - Verified with `test_suite.py` (`8/8` unseen + `4/4` lab fidelity), `run_rubric_experiments.py` (`0` FP on `19,212` held-out test), and 3 independent adversarial test batches (**`70/70` = `100%`** on live v3.7).

---

## Area 2: Code & Pipeline Trace (2 Marks)
*"What happens to this input, and what does this intermediate value mean?"*

### Live Trace Example
- **Input:** `sender="01122334455"`, `body="عميل البنك الأهلي العزيز: تم إيقاف بطاقتك البنكية مؤقتاً، حدث بياناتك عبر cib-verify-eg.top/login وأدخل CVV"`
- **Stage 1 — Lab 2 (`lab2_regex_shield.py`):**
  - `normalize_arabic_text()` converts `أإآ -> ا`, `ة -> ه`, replaces URL -> `__URL__`, phone -> `__PHONE__`.
  - Extracts `suspicious_urls = ["cib-verify-eg.top/login"]` (high-risk `.top` + brand spoof `CIB`).
  - Matches `sensitive_data_request` (`CVV`) + `urgency_threat` (`تم إيقاف بطاقتك`) -> `regex_risk_score = 1.0`.
- **Stage 2 — Lab 1 (`lab1_inspector_ner.py`):**
  - Tokenizes with NLTK (`word_tokenize`), runs spaCy Arabic `EntityRuler` + `en_core_web_sm`.
  - Extracts `البنك الأهلي المصري (BANK)` + `CIB (BANK)` from URL host.
  - Detects `DOMAIN_BRAND_SPOOF` (official domain `cibeg.com` vs `cib-verify-eg.top`) -> `inspector_risk_score = 0.72`.
- **Stage 3 — Lab 3 (`lab3_tfidf_classifier.py`):**
  - Dual `TfidfVectorizer` (Word 1–2 + Char 3–5) fused with 20 numeric Lab 1+2 features via `StandardScaler` -> calibrated Logistic Regression (`T=1.30`) -> `tfidf_scam_prob = 99%+`, plus `scam_centroid_cosine` vs `safe_centroid_cosine`.
- **Stage 4 — Lab 4 (`lab4_word2vec_sgns.py`):**
  - Averages L2-normalized 64-dim Word2Vec SGNS vectors weighted by IDF -> binary scam probability (`T=1.45`) + 5-class scam category (`bank_impersonation`) + centroid cosine similarity.
- **Stage 5 — Fusion (`fusion_engine.py`):**
  - Exact 100%-sum equation: `0.15*L1 + 0.25*L2 + 0.40*L3 + 0.20*L4` -> plus auditable Override (`impersonation + suspicious_url -> >= 92%`) -> Output: `SCAM 92%+`, `disable_links=True`.

---

## Area 3: Technical Reasoning (2 Marks)
*"Which alternative did you consider, and what would change if you used it?"*

| Design Choice | Credible Alternative | What Would Change If Switched? | Evidence / Technical Reason |
|---|---|---|---|
| **Dual Word `(1,2)` + Char `(3,5)` TF-IDF + 64-dim Word2Vec SGNS** | Fine-tuned AraBERT / MARBERT Transformer | Slightly higher semantic recall on unseen MSA phrasing, **but** ~400 MB model size, >150 ms CPU latency, impossible to run inside Cloudflare Workers (`<1 MB` edge budget) or offline on budget Android phones. | Our compact edge model is only **876 KB**, runs in **`<15 ms`** globally, and hits **99.53% Acc / 100% Precision** on `19,212` held-out test messages. |
| **Adding Char `(3,5)` N-Grams on top of Word `(1,2)`** | Word Unigrams `(1,1)` only | Accuracy drops from **99.70%** to **99.52%**, and deliberate Egyptian typos (`مبروق`, `فودفون`, `الراابط`) become OOV tokens. | Verified in `run_rubric_experiments.py` Controlled Comparison (`A/B/C/D` on fixed split & fixed `LogisticRegression C=3.0`). |
| **Hybrid 4-Lab + Stage-5 Context Guard** | Pure ML (TF-IDF only) without NER/Negation/Quotation | High held-out accuracy (`99.70%`), **but** fails catastrophically on quoted scam warnings (`94%` FP) and calm form-phishing advisory hijacks (`15%` FN), and cannot verify sender-vs-brand impersonation. | Proven in adversarial Round 3 & Batch 1–2 tests (`70/70` after Stage-5 vs `24/30` before). |

---

## Area 4: Results & Errors (2 Marks)
*"What does this result mean, and how would you investigate this failure?"*

1. **Practical meaning of `100.00% Precision` and `99.04% Recall` (`19,212` held-out test):**
   - Out of `9,750` safe test messages, **0** were falsely blocked (`FP = 0`) — critical so users never miss real bank OTPs or urgent family messages.
   - Out of `9,462` scam/spam test messages, `9,371` were caught and `91` were missed (`FN = 91`).
2. **What this metric CANNOT tell you:**
   - High held-out test accuracy on a merged corpus (`73k` synthetic Egyptian + `23k` public) does **not** guarantee immunity to novel adversarial phrasing (like quoted warnings, Franco-Arabic slang, or calm phishing without URLs) — that is why we built separate unseen adversarial suites (`70` live cases).
   - Also, our rarest class `bilingual_sms_scam` has only `642` examples (`0.67%` of corpus), so recall on UK/English chat-spam (`uci_sms_spam_real`: `87.50%`) and noisy Twitter spam (`hf_anwaarma_spam`: `77.05%`) is lower than on Egyptian financial smishing (`100%`).
3. **Real Error Example & Investigation Plan:**
   - **Actual FN from `rubric_experiments.json`:** `"هل سبق لك أن لاحظت أنه عندما تقود، فإن أي شخص يذهب أبطأ منك هو أحمق..."` (labeled spam in `hf_anwaarma_spam`, predicted `SAFE 1.3%`).
   - **Likely cause:** Dataset label noise — it is a generic Arabic joke/tweet with zero financial request, URL, phone, or urgency cue, so all 4 Labs correctly see no financial-fraud indicators.
   - **Test to confirm:** Manually audit a stratified sample of 30 `hf_anwaarma_spam` FNs to separate true label noise from genuine non-financial promotional spam, then measure Recall on *clean financial-scam-only* messages.
