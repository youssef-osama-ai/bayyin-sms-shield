# Speaker Notes — Bayyin_AIE241_Studio_Masterpiece

## Slide 01
Opening (Yousef Osama, 20s): Welcome doctors and TAs. We are Yousef Osama (224123927), Mohanad Mahmoud Ibrahim Afifi Mohamed (224113675), and Mohamed Waled (224126608).
Today we present BAYYIN — See Through Every Message — an Egyptian & Arabic SMS fraud detection system built directly on all four AIE241 course labs, trained on 83,158 unique messages, achieving 99.44% held-out accuracy with 100.0% precision (zero false positives), deployed live on Cloudflare Workers at sub-1 ms latency and shipped as an 18.55 MB Android Default-SMS replacement app.

## Slide 02
Rubric Coverage (Task & Data — Page 3):
- Clearly states target users (Egyptian smartphone & wallet users), exact input/output contract, and why language context/morphology matters.
- Emphasizes Hard Ham (safe messages containing words like 'مبروك' or 'فودافون كاش') and why blocking a real bank OTP is unacceptable (Precision = 100% is mission-critical).

## Slide 03
Rubric Coverage (Task & Data — Page 3, Box 3 & 4):
- Shows exact counts across all 13 categories (83,158 unique SMS).
- Explicitly measures our rarest class: bilingual_sms_scam has 642 messages (0.77% of the corpus) and explains what the model misses because of it (foreign shortcodes & bilingual promotional spam).
- Proactively discloses the 17.64% normalized template overlap in the Egyptian corpus while verifying 0 exact text leakage.

## Slide 04
Rubric Coverage (Method & Implementation — Page 3, Stage I/O formats & shapes):
- Traces exact formats and tensor shapes between every stage:
  1. Raw SMS string enters Lab 2 (Regex) & Lab 1 (NLTK + spaCy Arabic EntityRuler).
  2. Lab 2 outputs normalized text, URL/OTP tokens, highlight spans, and 11 numeric features.
  3. Lab 1 outputs token/POS stats, bank/wallet ORG entities, impersonation flag, and 9 numeric features.
  4. Lab 3 builds an (1, 80,000) sparse TF-IDF vector concatenated with 20 numeric features -> p_tfidf.
  5. Lab 4 maps tokens into a dense (64,) float32 document vector -> p_w2v + 5-class scam type.
  6. Fusion combines all 4 scores with high-precision safety overrides into a mobile-ready JSON verdict.

## Slide 05
Rubric Coverage (Text Processing & Representation — Page 3, all 4 checkboxes):
- Shows the exact same Arabic SMS before and after normalize_arabic_text().
- Explains what we kept vs skipped: we unify Alef/Ta-Marbuta, replace URLs with __URL__, and keep negation/digits intact (skipping aggressive stemming that loses scam cues).
- Highlights a real bug we found & fixed: naive elongation regex (.)\1{2,} corrupted '50000' -> '50'; changing it to ([^\d])\1{2,} preserves money amounts while compressing 'مبرووووك' -> 'مبروك'.
- Shows Lab 1 spaCy EntityRuler catching sender/entity impersonation (personal 011 mobile claiming National Bank of Egypt).

## Slide 06
Rubric Coverage (Controlled Comparison + Preserves vs Loses — Page 3):
- Directly satisfies the Controlled Comparison checkbox: holding dataset split and LogisticRegression(C=3.0, balanced) completely fixed, we vary only preprocessing & feature representation from A (Raw Unigrams) -> B (Normalized Unigrams) -> C (Word 1,2) -> D (Word 1,2 + Char 3,5).
- Result: Adding Character (3,5) n-grams achieves 100.00% Precision and lifts Scam F1 from 99.45% to 99.58% while eliminating OOV failures on scammer typos.
- Explicitly states what TF-IDF preserves (local bigrams, subword typos) and what it loses (unseen semantic synonyms), motivating Lab 4.

## Slide 07
Rubric Coverage (Lab 4 Embeddings, Training Settings & Technical Reasoning):
- Explains our pure-NumPy implementation of Word2Vec Skip-Gram with Negative Sampling (exact functions from Lab 4: context_words, sigmoid, sgns_loss, sgns_step, train_sgns).
- Explains the exact training setting impact: switching from Full Softmax (8,868 row updates/step) to SGNS k=4 (5 row updates/step) makes training over 1,307,146 context pairs ~1,700x faster while converging smoothly from 1.7335 to 0.7906.
- Notes how IDF-weighted pooling creates a 64-dim dense vector that powers 5-class Egyptian scam categorization at 96.80% accuracy.

## Slide 08
Rubric Coverage (Method & Implementation + Individual Contribution Problem/Fix):
- Walks through the exact weighted fusion formula and why Lab 1 is an additive booster rather than an average-diluting term.
- Highlights the concrete unseen-synonym bug we caught during testing ('تهانينا رقمك ربح مكافأة مالية' jumped from 51% to 93% SCAM after our fix, passing 8/8 unseen tests).
- Explains the precision-preserving OTP guard that guarantees zero legitimate bank OTPs are ever blocked.

## Slide 09
Rubric Coverage (Method & Implementation + Individual Technical Reasoning):
- Directly answers the classic committee question: 'Why didn't you just fine-tune AraBERT/MARBERT?'
- Gives concrete quantified trade-offs: 865.9 KB vs ~540 MB (600x smaller), <1 ms vs 50-250 ms, zero GPU cost, full Arabic explainability, and direct 1:1 alignment with AIE241 Labs 1–4.

## Slide 10
Rubric Coverage (Experimental Evaluation — Page 4):
- Compares every layer against Majority-Class Baseline on the exact same held-out 16,632 test split.
- Explains why Precision (100%) + Scam F1 (99.45%) matter more than raw accuracy alone.
- Shows exact leakage audit numbers (0 exact overlap, 17.64% normalized template overlap) with complete scientific honesty.

## Slide 11
Rubric Coverage (Results & Errors — Page 5: 'Interpret in practical terms & explain what the number cannot tell you'):
- Proves the system didn't just memorize Egyptian templates: across 3 completely independent real public datasets (UCI SMS Spam 98.15%, HF Anwaarma 98.00%, HF Arabic Spam 97.90%), Precision stays 100.00% (0 False Positives).
- Explicitly states what the 99.44% static benchmark cannot prove (resistance to completely unseen future slang without live feedback loops).

## Slide 12
Rubric Coverage (Experimental Evaluation Box 6 + Individual Results & Errors):
- Shows the exact Confusion Matrix: TN=8,096, FP=0, FN=93, TP=8,443. Zero Egyptian scams missed (100% Egyptian F1).
- Dissects a real False Negative (SPEEDCHAT to UK shortcode 80155): Lab 3 caught it at 75.3%, but Lab 2 gave 0% because it checks Egyptian 11-digit mobiles rather than 5-digit UK shortcodes.
- Proposes an exact controlled test to confirm the root cause.

## Slide 13
Shows how BAYYIN goes far beyond a static notebook:
- Compact 865.9 KB edge model exported to Cloudflare Workers running live globally at <1 ms.
- Real Flutter + Kotlin Android Default-SMS replacement app (Bayyin_v1.0.apk), optimized with R8 minification & arm64 targeting from 51.1 MB down to 18.55 MB.
- Full FastAPI local server + interactive 3D Web Showcase + 8/8 automated test suite.

## Slide 14
Live Demo Script (2 Minutes — Page 4 Rubric):
1. Open Bayyin_v1.0.apk on Android (or Notebook Part 8) and show the green Edge Active indicator.
2. Invite the instructor/TA to dictate Test 1 (an unseen Arabic scam with typos) — STATE OUR EXPECTATION OUT LOUD BEFORE PRESSING SCAN, then inspect all 4 lab scores.
3. Run Test 2 (a challenging Hard Ham with 'مبروك' or 'فودافون كاش' or a bank OTP) — state expectation (SAFE/OTP), compare against actual output, and explain any edge case transparently.

## Slide 15
Rubric Coverage (GitHub Repository + Individual Contributions):
- Displays all 3 team members with exact university IDs and concrete verifiable ownership so each member can immediately open their code/experiment during the 8-mark individual discussion.
- Confirms every GitHub repository checklist item from Page 2 of the AIE241 guide.

## Slide 16
Closing Slide (Academic Standard — stays on screen during Q&A, never a blank 'Thank You'):
- Summarizes our 3 concrete claims, honest limitations/future work, and complete citations.
- Keeps team names & IDs visible for the individual 8-mark discussion.
