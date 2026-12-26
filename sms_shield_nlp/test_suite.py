"""
End-to-End Verification Suite for SMS Shield (Bayyin — AIE241)
  Part 1: Exact 4-Lab Millimeter Fidelity Verification (Lab_1 .. Lab_4 functions & libraries)
  Part 2: Live Unseen Egyptian SMS End-to-End 4-Lab Fusion Test (8 cases)
  Part 3: FastAPI REST Endpoint Verification (/health, /api/v1/analyze, /api/v1/stats)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from nlp_engine.fusion_engine import SMSShieldAnalyzer
from nlp_engine.lab1_inspector_ner import mini_nlp_inspector
from nlp_engine.lab2_regex_shield import (
    convert_dates_to_iso,
    extract_structured_info,
    is_valid_course_code,
    regex_sent_split,
    regex_tokenize,
    show,
)
from nlp_engine.lab3_tfidf_classifier import (
    bow_manual,
    co_matrix,
    compute_sparsity,
    manual_tfidf,
    one_hot as lab3_one_hot,
    student_one_hot,
)
from nlp_engine.lab4_word2vec_sgns import (
    bag_of_words,
    context_words,
    new_vectors,
    one_hot as lab4_one_hot,
    sgns_loss,
    sgns_step,
    sigmoid,
    softmax,
    train_full_softmax,
    train_sgns,
)

TEST_CASES = [
    {
        "name": "1. Egyptian Typo Prize Scam (مبروق كسب)",
        "sender": "01099887766",
        "body": "مبروق كسب 50000 جنيه من فودفون كاش! اضغط على الراابط bit.ly/win999 وسجل بيانات الكارت فوراً",
        "expected_status": "SCAM",
    },
    {
        "name": "2. Bank Impersonation from Personal Mobile",
        "sender": "01122334455",
        "body": "عميل البنك الأهلي العزيز تم إيقاف بطاقتك البنكية مؤقتاً، حدث بياناتك عبر cib-verify-eg.top/login وأدخل CVV",
        "expected_status": "SCAM",
    },
    {
        "name": "3. Vodafone Cash Mistake Transfer Scam",
        "sender": "01234567890",
        "body": "يا استاذ معلش حولتلك 1500 جنيه فودافون كاش بالغلط والله، رجعهملي سريع على 01055443322",
        "expected_status": "SCAM",
    },
    {
        "name": "4. Unseen Synonym Prize Scam (tests Lab 4 Embeddings!)",
        "sender": "01511223344",
        "body": "تهانينا رقمك ربح مكافأة مالية فورية 40000 جنيه، كلمنا على 01011223344 لاستلام هديتك الآن",
        "expected_status": "SCAM",
    },
    {
        "name": "5. Hard Ham — Friend Congratulating on Graduation",
        "sender": "01012345678",
        "body": "ألف مبروك يا يوسف على التخرج والنجاح، عقبال الدكتوراه يا صاحبي",
        "expected_status": "SAFE",
    },
    {
        "name": "6. Hard Ham — Friend Asking for Dinner Money",
        "sender": "01198765432",
        "body": "لو سمحت يا أحمد ابعتلي 150 جنيه فودافون كاش حق العشاء لما تروح",
        "expected_status": "SAFE",
    },
    {
        "name": "7. Official Bank OTP (should trigger Blue OTP Card)",
        "sender": "NBE",
        "body": "رمز التحقق الخاص بك هو 482910. صالح لمدة 5 دقائق. لا تشاركه مع أي شخص. البنك الأهلي المصري",
        "expected_status": "OTP",
    },
    {
        "name": "8. Official Bank Purchase Notification",
        "sender": "CIB",
        "body": "تم خصم مبلغ 420.00 جنيه من بطاقتك المنتهية بـ 8821 لدى كارفور. الرصيد المتاح 6500 جنيه.",
        "expected_status": "SAFE",
    },
]


def verify_exact_lab_fidelity(analyzer: SMSShieldAnalyzer) -> None:
    print("=" * 80)
    print("PART 1: EXACT 4-LAB MILLIMETER FIDELITY CHECK (Lab_1 .. Lab_4)")
    print("=" * 80)

    # --- LAB 1 CHECK ---
    lab1_challenge = (
        "Apple CEO Tim Cook visited London on Monday. "
        "He announced that the company will invest in artificial intelligence. "
        "The announcement surprised many analysts."
    )
    insp = mini_nlp_inspector(lab1_challenge)
    assert insp["part_a_stats"]["sentence_count"] == 3
    assert "Tim Cook" in insp["part_c_entities"]["people"]
    assert "Apple" in insp["part_c_entities"]["organizations"]
    assert "London" in insp["part_c_entities"]["locations"]
    assert "Monday" in insp["part_c_entities"]["dates"]
    assert len(insp["part_d_pos"]["nouns"]) > 0 and len(insp["part_d_pos"]["verbs"]) > 0
    print("[PASS] Lab 1 (NLTK word_tokenize/sent_tokenize + spaCy en_core_web_sm POS & NER + Mini NLP Inspector)")

    # --- LAB 2 CHECK ---
    hl, cnt = show(r"cat", "The cat sat on the mat.")
    assert hl == "The [cat] sat on the mat." and cnt == 1
    assert regex_tokenize("I can't believe it's only $9.99!!") == [
        "I", "can", "'t", "believe", "it", "'s", "only", "$9.99", "!", "!"
    ]
    assert is_valid_course_code("AIE301") is True and is_valid_course_code("cse233") is False
    assert convert_dates_to_iso("Exam 25/11/2026") == "Exam 2026-11-25"
    # Exact Lab 2 lesson: naive regex splits "Dr.", while clean sentences split into 3
    assert len(regex_sent_split("Ali teaches AI. Does he teach NLP? Yes!")) == 3
    assert len(regex_sent_split("Dr. Ali teaches AI. Does he teach NLP? Yes!")) == 4
    lab2_announcement = (
        "The NLP course (AIE301) and OS lab (CSE233) on 05/11/2026 at 10:30. "
        "Fees: 150 EGP for students, 300 EGP for guests. "
        "Contact mona.hassan@uni.edu.eg phone 01012345678. "
        "Follow #GU_AI @GalalaUni https://www.uni.edu.eg/events/nlp-2026"
    )
    info = extract_structured_info(lab2_announcement)
    assert info["emails"] == ["mona.hassan@uni.edu.eg"]
    assert info["phones"] == ["01012345678"]
    assert info["dates"] == ["05/11/2026"]
    assert info["times"] == ["10:30"]
    assert info["courses"] == ["AIE301", "CSE233"]
    assert info["total_fees"] == 450
    assert info["hashtags"] == ["#GU_AI"] and info["mentions"] == ["@GalalaUni"]
    print("[PASS] Lab 2 (re.findall/search/match/sub/split/finditer + Counter + show() + v4 tokenizer + Final Extractor)")

    # --- LAB 3 CHECK ---
    vocab = ["boring", "good", "movie", "not", "the"]
    assert np.array_equal(lab3_one_hot("good", vocab), student_one_hot("good", vocab))
    assert bow_manual(["the", "movie", "good", "good"], vocab).tolist() == [0, 2, 1, 0, 1]
    c_mat = np.array([[1, 1, 1, 0], [1, 1, 0, 1]])
    tf_m, idf_m, tfidf_m = manual_tfidf(c_mat)
    assert np.isclose(idf_m[0], 0.0) and tfidf_m.shape == c_mat.shape
    ctx_toks = [["i", "like", "deep", "learning"], ["i", "like", "nlp"], ["i", "enjoy", "flying"]]
    ctx_words = sorted({w for s in ctx_toks for w in s})
    cm = co_matrix(ctx_toks, ctx_words, radius=1)
    assert np.array_equal(cm, cm.T) and cm.sum() > 0
    assert 0.9 < compute_sparsity(analyzer.tfidf_model.count_vectorizer.transform(["مبروك كسبت"])) <= 1.0
    sim_scam, sim_safe = analyzer.tfidf_model.centroid_cosine_scores("مبروك كسبت 50000 جنيه فودافون كاش")
    assert sim_scam > sim_safe
    print(
        f"[PASS] Lab 3 (one_hot, bow_manual, CountVectorizer sparsity={analyzer.tfidf_model.bow_sparsity:.4f}, "
        f"manual_tfidf, co_matrix, TfidfVectorizer + cosine_similarity scam={sim_scam} > safe={sim_safe})"
    )

    # --- LAB 4 CHECK ---
    toy_vocab = ["cat", "chases", "dog", "mouse", "the"]
    w2i = {w: i for i, w in enumerate(toy_vocab)}
    assert int(lab4_one_hot("dog", w2i).sum()) == 1
    assert int(bag_of_words(["the", "dog", "chases", "the", "mouse"], w2i).sum()) == 5
    assert context_words(["the", "dog", "chases", "the", "mouse"], 1, radius=1) == ["the", "chases"]
    w_in, w_out = new_vectors(len(toy_vocab), 8, seed=42)
    probs = softmax(w_out @ w_in[w2i["dog"]])
    assert np.isclose(probs.sum(), 1.0)
    cbow_m = train_full_softmax([([0, 1], 2), ([1, 3], 4)], vocab_size=len(toy_vocab), vector_size=4, epochs=5)
    assert cbow_m["input_vectors"].shape == (len(toy_vocab), 4)
    w_in_s, w_out_s = w_in.copy(), w_out.copy()
    loss_before = sgns_step(w_in_s, w_out_s, w2i["cat"], w2i["chases"], [w2i["mouse"], w2i["the"]])
    changed_rows = int(np.any(w_out_s != w_out, axis=1).sum())
    scores_after = w_out_s[[w2i["chases"], w2i["mouse"], w2i["the"]]] @ w_in_s[w2i["cat"]]
    loss_after = sgns_loss(scores_after, np.array([1, 0, 0]))
    assert changed_rows == 3 and loss_after < loss_before
    mini_sgns = train_sgns([(0, 1), (2, 1)], vocab_size=len(toy_vocab), vector_size=4, epochs=5, noise_count=2)
    assert mini_sgns["input_vectors"].shape == (len(toy_vocab), 4)
    sg_preds = analyzer.w2v_model.predict_skipgram_neighbors("مبروك", top_k=3)
    assert len(sg_preds) == 3 and float(sg_preds.sum()) <= 1.0
    assert analyzer.w2v_model.static_embeddings is not None
    print(
        f"[PASS] Lab 4 (one_hot, bag_of_words, context_words, new_vectors, softmax, train_full_softmax, "
        f"sigmoid, sgns_loss {loss_before:.3f}->{loss_after:.3f}, sgns_step changed={changed_rows} rows, "
        f"train_sgns + static_embeddings {analyzer.w2v_model.static_embeddings.shape})"
    )


def main() -> None:
    analyzer = SMSShieldAnalyzer.load(ROOT / "artifacts")
    verify_exact_lab_fidelity(analyzer)

    passed = 0
    print("\n" + "=" * 80)
    print("PART 2: LIVE TEST ON UNSEEN EGYPTIAN SMS MESSAGES (ALL 4 LABS)")
    print("=" * 80)
    for tc in TEST_CASES:
        res = analyzer.analyze(body=tc["body"], sender=tc["sender"])
        ok = res["status"] == tc["expected_status"]
        passed += int(ok)
        mark = "PASS" if ok else "FAIL"
        print(f"\n[{mark}] {tc['name']}")
        print(f"   Expected: {tc['expected_status']} | Got: {res['status']} ({res['ui_badge_color']}) | Risk: {res['risk_score']}%")
        print(f"   Category: {res['category_ar']} | Disable Links: {res['disable_links']}")
        if res["extracted"]["otp_code"]:
            print(f"   OTP Code Extracted: {res['extracted']['otp_code']}")
        if res["reasons_ar"]:
            print(f"   Reasons: {res['reasons_ar']}")
        lb = res["labs_breakdown"]
        print(
            f"   Labs -> L1(NER): {lb['lab_1_inspector_ner']['risk_score']}% | "
            f"L2(Regex): {lb['lab_2_regex_shield']['risk_score']}% | "
            f"L3(TF-IDF): {lb['lab_3_tfidf_ngrams']['scam_probability']}% "
            f"(cos_scam={lb['lab_3_tfidf_ngrams']['scam_centroid_cosine']}) | "
            f"L4(Word2Vec): {lb['lab_4_word2vec_sgns']['scam_probability']}%"
        )

    print("\n" + "=" * 80)
    print(f"UNSEEN TEST SCORE: {passed}/{len(TEST_CASES)} PASSED")
    print("=" * 80)
    assert passed == len(TEST_CASES), f"Expected all {len(TEST_CASES)} unseen tests to pass, got {passed}!"

    # Part 3: FastAPI endpoints directly via TestClient
    try:
        from fastapi.testclient import TestClient
        from api.main import app

        client = TestClient(app)
        h = client.get("/health")
        assert h.status_code == 200 and h.json()["models_ready"] is True

        r = client.post("/api/v1/analyze", json={
            "sender": "01099887766",
            "body": "مبروق كسب 50000 جنيه ادخل bit.ly/egwin الآن",
        })
        assert r.status_code == 200
        payload = r.json()
        assert payload["status"] == "SCAM" and payload["disable_links"] is True

        s = client.get("/api/v1/stats")
        assert s.status_code == 200 and s.json()["runtime"]["total_analyzed"] >= 1
        print("\n[PASS] Part 3: FastAPI endpoints (/health, /api/v1/analyze, /api/v1/stats) verified!")
    except ImportError:
        print("\nNote: httpx not installed, skipped TestClient check (FastAPI code still ready).")


if __name__ == "__main__":
    main()
