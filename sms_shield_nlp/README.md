# 🛡️ Bayyin / SMS Shield NLP — Egyptian & Arabic Scam Detection Engine (AIE241)

محرك ذكاء اصطناعي متكامل + REST API (FastAPI + Cloudflare Workers Edge) لكشف رسائل النصب والاحتيال باللهجة المصرية والعربية الفصحى، مبني ومطابق بالملي على **الـ 4 لابات بتوع مادة Natural Language Processing (AIE241)** (`Lab_1.ipynb` إلى `Lab_4.ipynb`) بنفس المكتبات والفانكشنز والخوارزميات، ومربوط مباشرةً بتطبيق الموبايل Flutter (`Bayyin_v1.0.apk`).

---

## 🔗 ربط كل جزء في المشروع بـ Labs المادة (مطابقة 1:1)

| الملف / الوحدة | الـ Lab المُستخدَم | المكتبات والفانكشنز المطبّقة بالنص من اللاب | دوره في التطبيق |
|---|---|---|---|
| `nlp_engine/lab1_inspector_ner.py` | **Lab 1** (`Lab_1.ipynb`) | `nltk` (`word_tokenize`, `sent_tokenize`), `spacy` (`spacy.load("en_core_web_sm")`, `spacy.blank("ar")` + `EntityRuler`, `spacy.explain`, `token.pos_`, `token.tag_`, `doc.ents`), `Counter`, `string`, `math`, `mini_nlp_inspector()` | فحص الإحصائيات اللغوية والـ POS/NER واستخراج الجهات الرسمية المصرية (البنك الأهلي، CIB، فودافون كاش، البريد المصري...) وكشف **انتحال الشخصية** لما رقم `010` يتكلم بصفة بنك. |
| `nlp_engine/lab2_regex_shield.py` | **Lab 2** (`Lab_2.ipynb`) | `re` (`findall`, `search`, `match`, `sub`, `split`, `finditer`), `Counter`, `show()`, `regex_tokenize()` (v4), `regex_sent_split()`, `is_valid_course_code()`, `convert_dates_to_iso()`, `extract_structured_info()` | توحيد الحروف العربية وضغط المد (`مبرووووك -> مبروك`)، استخراج الروابط المشبوهة والأرقام المصرية (`01[0125]\d{8}`) والمبالغ والتواريخ والإيميلات وأكواد الـ OTP، وتحديد أماكن التظليل الأحمر. |
| `nlp_engine/lab3_tfidf_classifier.py` | **Lab 3** (`Lab_3.ipynb`) | `numpy`, `pandas`, `Counter`, `defaultdict`, `CountVectorizer` (`binary=True` + sparsity), `TfidfVectorizer` (Word `(1,2)` + Char `(3,5)`), `cosine_similarity`, `one_hot()`, `student_one_hot()`, `bow_manual()`, `manual_tfidf()`, `co_matrix()` | حساب الـ BoW والـ Sparsity ومصفوفة التواجد المشترك `co_matrix` لكلمات النصب، وكشف عبارات النصب بـ Word/Char N-Grams وحساب `cosine_similarity` مقابل مركز رسائل النصب مقابل الآمنة. |
| `nlp_engine/lab4_word2vec_sgns.py` | **Lab 4** (`Lab_4.ipynb`) | `numpy`, `pandas`, `one_hot()`, `bag_of_words()`, `context_words()`, `new_vectors()`, `softmax()`, `train_full_softmax()` (CBOW/Skip-gram), `sigmoid()`, `sgns_loss()`, `sgns_step()`, `train_sgns()`, `static_embeddings` | تدريب Pure-NumPy Word2Vec SGNS بـ 64 بُعد على 83,158 رسالة مع تتبع انخفاض `sgns_loss` (`1.7335 -> 0.7906`) لفهم المرادفات (`فودافون ≈ فودفون`, `بطاقتك ≈ كارتك`, `مبروك ≈ مبروق`) وتصنيف نوع النصب من 5 فئات. |
| `nlp_engine/fusion_engine.py` | **دمج الـ 4 لابات معاً** | Weighted Hybrid Ensemble + Explainable AI | إصدار القرار النهائي (`SAFE` / `OTP` / `SUSPICIOUS` / `SCAM`) + نسبة الخطورة `0–100%` + الأسباب بالعربي + تعطيل الروابط. |

---

## 🚀 طريقة التشغيل السريعة

### 1. تثبيت المكتبات (بما فيها NLTK و spaCy من Lab 1)
```powershell
python -m pip install -r sms_shield_nlp/requirements.txt
python -m spacy download en_core_web_sm
python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"
```

### 2. تدريب الموديلات على 83,158 رسالة وتشغيل اختبارات المطابقة الـ 4 لابات
```powershell
python sms_shield_nlp/train_models.py
python sms_shield_nlp/test_suite.py
```

### 3. تشغيل السيرفر المحلي (FastAPI) أو التصدير لـ Cloudflare Workers
```powershell
cd sms_shield_nlp
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```
- التوثيق التفاعلي المحلي: `http://127.0.0.1:8000/docs`
- السيرفر السحابي المباشر (Cloudflare Workers): `https://bayyin-nlp-api.quran1.workers.dev`
