"""Live HTTPS smoke test against the deployed Bayyin Cloudflare Workers API."""

import json
import urllib.request

BASE = "https://bayyin-nlp-api.quran1.workers.dev"

req_h = urllib.request.Request(f"{BASE}/health", headers={"User-Agent": "BayyinTest/1.0"})
print("HEALTH:", json.loads(urllib.request.urlopen(req_h, timeout=15).read().decode("utf-8")))

tests = [
    ("01099887766", "مبروق كسب 50000 جنيه من فودفون كاش! اضغط bit.ly/egwin وسجل بيانات الكارت", "SCAM"),
    ("01122334455", "عميل البنك الأهلي تم إيقاف بطاقتك البنكية حدث بياناتك عبر cib-verify.top/login وأدخل CVV", "SCAM"),
    ("01234567890", "يا أستاذ معلش حولتلك 1500 جنيه فودافون كاش بالغلط والله، رجعهملي على 01055443322", "SCAM"),
    ("01012345678", "ألف مبروك يا يوسف على التخرج والنجاح عقبال الدكتوراه يا صاحبي", "SAFE"),
    ("NBE", "رمز التحقق الخاص بك هو 482910. صالح لمدة 5 دقائق. لا تشاركه مع أي شخص. البنك الأهلي المصري", "OTP"),
]

passed = 0
for sender, body, expected in tests:
    req = urllib.request.Request(
        f"{BASE}/api/v1/analyze",
        data=json.dumps({"sender": sender, "body": body}).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "BayyinTest/1.0"},
        method="POST",
    )
    res = json.loads(urllib.request.urlopen(req, timeout=15).read().decode("utf-8"))
    ok = res["status"] == expected
    passed += int(ok)
    lb = res["labs_breakdown"]
    print(
        f"[{'PASS' if ok else 'FAIL'}] {sender:<12} -> {res['status']:<4} ({res['risk_score']}%) "
        f"| {res['category_ar']} | L1={lb['lab_1_inspector_ner']['risk_score']}% "
        f"L2={lb['lab_2_regex_shield']['risk_score']}% "
        f"L3={lb['lab_3_tfidf_ngrams']['scam_probability']}% "
        f"L4={lb['lab_4_word2vec_sgns']['scam_probability']}% "
        f"| {res['latency_ms']}ms"
    )
print(f"\nLIVE CLOUD API SCORE: {passed}/{len(tests)} PASSED")
