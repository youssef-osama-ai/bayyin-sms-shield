"""
==============================================================================
MODULE 1: ARABIC REGEX SHIELD & INFORMATION EXTRACTOR
==============================================================================
[USED FROM: Lab 2 — Regular Expressions (Lab_2.ipynb)]
Exact libraries, helpers, and concepts applied directly from Lab 2:
  - Libraries: `re`, `collections.Counter`
  - Exact Lab 2 helper `show(pattern, text, flags=0)` using `re.finditer` +
    `re.sub` to wrap matches in `[...]` and count matches
  - All 5 Lab 2 `re` toolbox functions: `re.findall`, `re.search`, `re.match`,
    `re.sub`, `re.split` (+ `re.finditer`)
  - Part 1–3: Character classes, Quantifiers (`+`, `*`, `?`, `{n,m}`), lazy `.*?`,
    Anchors (`^`, `$`, `\\b`) — including `is_valid_course_code` & Egyptian phone
    pattern `01[0125]\\d{8}`
  - Part 4–5: `re.sub` noisy-text cleaning, capturing groups `(...)`,
    non-capturing groups `(?:...)`, and backreference date rewrite `DD/MM/YYYY -> YYYY-MM-DD`
  - Part 6: Upgraded regex tokenizer v4 (`r"\\$?\\d+(?:\\.\\d+)?|\\w+|'\\w+|[^\\w\\s]"`)
    and `Counter(words).most_common(3)` word frequencies
  - Final Challenge: Mini Information Extractor (`emails`, `phones`, `dates`,
    `times`, `courses`, `fees`, `total_fees`, `hashtags`, `mentions`, `urls`)
==============================================================================
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


# ----------------------------------------------------------------------------
# Exact Lab 2 Helper Functions (verbatim patterns & signatures from Lab_2.ipynb)
# ----------------------------------------------------------------------------
def show(pattern: str | re.Pattern, text: str, flags: int = 0, verbose: bool = False) -> Tuple[str, int]:
    """
    [Exact Lab 2 helper] Wrap every regex match in [ ] and count matches.
    Matches Lab_2.ipynb `show(pattern, text, flags=0)` verbatim; returns
    `(highlighted, count)` so both CLI notebooks and the API can use it.
    """
    if isinstance(pattern, re.Pattern):
        matches = list(pattern.finditer(text))
        highlighted = pattern.sub(lambda m: f"[{m.group(0)}]", text)
    else:
        matches = list(re.finditer(pattern, text, flags))
        highlighted = re.sub(pattern, lambda m: f"[{m.group(0)}]", text, flags=flags)
    if verbose:
        print(f"{highlighted}   -> {len(matches)} match(es)")
    return highlighted, len(matches)


# Lab 2 Part 6 Task 6a — Upgraded v4 Regex Tokenizer pattern
TOKENIZER_V4_PATTERN = r"\$?\d+(?:\.\d+)?|\w+|'\w+|[^\w\s]"


def regex_tokenize(text: str) -> List[str]:
    """[Exact Lab 2 Part 6a] Regex v4 tokenizer preserving prices, contractions, and punctuation."""
    return re.findall(TOKENIZER_V4_PATTERN, text or "")


def regex_sent_split(paragraph: str) -> List[str]:
    """[Exact Lab 2 Part 6] Sentence splitting via lookbehind `re.split`."""
    if not paragraph or not paragraph.strip():
        return []
    return [s.strip() for s in re.split(r"(?<=[.!?؟])\s+", paragraph.strip()) if s.strip()]


def is_valid_course_code(code: str) -> bool:
    """[Exact Lab 2 Task 3a] Anchor validation `^[A-Z]{3}\\d{3}$` via `re.search`."""
    return bool(re.search(r"^[A-Z]{3}\d{3}$", code or ""))


def convert_dates_to_iso(text: str) -> str:
    """[Exact Lab 2 Task 5c] Capturing groups + backreferences: DD/MM/YYYY -> YYYY-MM-DD."""
    return re.sub(r"(\d{2})/(\d{2})/(\d{4})", r"\3-\2-\1", text or "")


# ----------------------------------------------------------------------------
# Arabic Normalization & Core SMS Fraud Regex Patterns
# ----------------------------------------------------------------------------
ARABIC_DIACRITICS_RE = re.compile(r"[\u0617-\u061A\u064B-\u0652\u0670\u0640]+")
ARABIC_INDIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")

# Safe / Trusted URL domains (prevent false positives on legit university/colab/bank links)
TRUSTED_DOMAINS = (
    "google.com",
    "colab.research.google.com",
    "gu.edu.eg",
    "nbe.com.eg",
    "cibeg.com",
    "banquemisr.com",
    "instapay.eg",
    "vodafone.com.eg",
    "orange.eg",
    "te.eg",
    "egyptpost.org",
    "youtube.com",
    "youtu.be",
    "github.com",
)

# Shorteners & high-risk phishing TLDs
SUSPICIOUS_URL_HINTS = (
    "bit.ly",
    "tinyurl.com",
    "cutt.ly",
    "shorturl.at",
    "t.co",
    "rb.gy",
    "is.gd",
    ".xyz",
    ".top",
    ".site",
    ".club",
    ".online",
    ".info",
    ".click",
    ".vip",
)

# Core extraction patterns (exact Lab 2 Final Challenge patterns + Egyptian SMS extensions)
EMAIL_PATTERN = r"[a-zA-Z0-9._+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
EGYPTIAN_PHONE_PATTERN = r"(?<!\d)(?:\+?20)?0?1[0125]\d{8}(?!\d)"
DATE_PATTERN = r"\b\d{2}/\d{2}/\d{4}\b"
TIME_PATTERN = r"\b\d{1,2}:\d{2}\b"
COURSE_PATTERN = r"\b[A-Z]{3}\d{3}\b"
FEE_PATTERN = r"(\d+)\s*(?:EGP|جنيه|جنية|جنييه)"
HASHTAG_PATTERN = r"#\w+"
MENTION_PATTERN = r"(?<!\S)@\w+"
URL_PATTERN = (
    r"(?:https?://\S+|(?:bit\.ly|tinyurl\.com|cutt\.ly|shorturl\.at|rb\.gy)/\S+|"
    r"\b[a-zA-Z0-9-]+\.(?:xyz|top|site|club|online|info|click)/\S*)"
)

URL_RE = re.compile(URL_PATTERN, re.IGNORECASE)
EGYPTIAN_PHONE_RE = re.compile(EGYPTIAN_PHONE_PATTERN)
MONEY_AMOUNT_RE = re.compile(
    r"(?:\b\d[\d,\.]*\s*(?:جنيه|جنية|جنييه|الف|ألف|مليون|دولار|EGP|USD|\$)|\b(?:ربع|نص|نصف)\s+مليون\s+جنيه)",
    re.IGNORECASE,
)
OTP_CODE_RE = re.compile(r"(?<!\d)\d{4,8}(?!\d)")

# High-risk semantic trigger patterns (with typo tolerance for Egyptian Arabic)
SCAM_PATTERNS: List[Tuple[str, str, float, re.Pattern]] = [
    (
        "fake_prize_trigger",
        "ادعاء بالفوز بجائزة أو مسابقة مالية",
        0.38,
        re.compile(
            r"(?:مبرو+[كق]\s*(?:كسبت?|فزت|ربحت?)|تهانينا.{0,20}(?:كسبت?|فزت|فاز|ربحت?)|تم\s*اختيار\s*رقمك|مسابق[ةه]\s*الحلم|(?:كسبت?|ربحت?)\s*(?:جائز[ةه]|جايز[ةه]|مكاف[اأ]ة|هدي[ةه]|ايفون|آيفون|\d+))",
            re.IGNORECASE,
        ),
    ),
    (
        "sensitive_data_request",
        "طلب بيانات بنكية أو شخصية حساسة (رقم الكارت / CVV / OTP / رقم قومي)",
        0.48,
        re.compile(
            r"(?:رقم\s*(?:الكارت|البطاق[ةه]|الحساب)|بيانات\s*(?:الكارت|البطاق[ةه])|cvv|pin\s*المحفظ[ةه]|الرقم\s*السري|الرقم\s*القومي|صور[ةه]\s*البطاق[ةه]|الـ?\s*16\s*رقم|تاريخ\s*الانتهاء|(?:ابعت|ارسل|شارك|قولنا)\s*(?:كود|رمز))",
            re.IGNORECASE,
        ),
    ),
    (
        "urgency_threat",
        "أسلوب ضغط واستعجال أو تهديد بإيقاف الحساب/البطاقة",
        0.34,
        re.compile(
            r"(?:تم\s*(?:ايقاف|إيقاف|تعليق|تجميد)\s*(?:بطاقتك|حسابك|محفظتك)|سيتم\s*(?:تجميد|ايقاف|إيقاف|اغلاق|إغلاق|فصل)|معرض\s*لل[اإ]غلاق|خلال\s*(?:ساعتين|24\s*ساع[ةه]|12\s*ساع[ةه]|ساعات)|قبل\s*(?:ال[اإ]يقاف|انتهاء\s*المهل[ةه])|تحديث\s*البيانات|حدث\s*بياناتك)",
            re.IGNORECASE,
        ),
    ),
    (
        "wallet_mistake_scam",
        "حيلة التحويل بالخطأ على المحفظة الإلكترونية وطلب الإرجاع",
        0.45,
        re.compile(
            r"(?:حولت(?:لك|هم).{0,25}بالغلط|تحويل.{0,25}بالغلط|رجعهم\s*عل[ىي]|ابعتهم(?:لي)?\s*تاني|حولهم(?:لي)?\s*(?:سريع|تاني))",
            re.IGNORECASE,
        ),
    ),
    (
        "upfront_fee_scam",
        "طلب دفع رسوم أو تحويل رصيد لاستلام جائزة أو وظيفة أو شحنة",
        0.36,
        re.compile(
            r"(?:رسوم\s*(?:اداري[ةه]|إداري[ةه]|تخليص|جمارك|تسجيل)|ابعت\s*رصيد|حول\s*رسوم|ادفع\s*(?:\d+|فورا|فوراً))",
            re.IGNORECASE,
        ),
    ),
    (
        "fake_job_easy_money",
        "وعد بربح سريع أو شغل من البيت بمقابل مبالغ فيه",
        0.35,
        re.compile(
            r"(?:دخل\s*يومي|ربح\s*(?:مضمون|فوري)|ضاعف\s*فلوسك|لايكات\s*عل[ىي]\s*(?:تيك\s*توك|يوتيوب)|ارباح\s*يومي[ةه]|مرتب\s*\d+\s*جنيه\s*(?:يومي|اسبوعي))",
            re.IGNORECASE,
        ),
    ),
]

# Legitimate OTP cues (when no scam red flags exist)
OTP_CUE_RE = re.compile(
    r"(?:رمز\s*(?:التحقق|الامان|الأمان)|كود\s*(?:التفعيل|التحقق|التأكيد)|verification\s*code|one[-\s]*time|(?:\bOTP\b))",
    re.IGNORECASE,
)
OTP_WARNING_PHRASE_RE = re.compile(
    r"(?:لا\s*تشارك|عدم\s*مشارك|never\s*share|do\s*not\s*share)",
    re.IGNORECASE,
)


def extract_structured_info(text: str) -> Dict[str, Any]:
    """
    [Exact Lab 2 Final Challenge — Mini Information Extractor]
    Uses `re.findall` & `Counter` to extract emails, Egyptian phones, dates,
    times, course codes, fees (+ total_fees), hashtags, mentions, urls, and top-3 words.
    """
    raw = text or ""
    emails = re.findall(EMAIL_PATTERN, raw)
    phones = re.findall(EGYPTIAN_PHONE_PATTERN, raw)
    dates = re.findall(DATE_PATTERN, raw)
    times = re.findall(TIME_PATTERN, raw)
    courses = re.findall(COURSE_PATTERN, raw)
    fees = re.findall(FEE_PATTERN, raw, flags=re.IGNORECASE)
    total_fees = sum(int(f) for f in fees if f.isdigit())
    hashtags = re.findall(HASHTAG_PATTERN, raw)
    mentions = re.findall(MENTION_PATTERN, raw)
    urls = [u.rstrip(".,!?)") for u in re.findall(URL_PATTERN, raw, flags=re.IGNORECASE)]
    words = re.findall(r"[\u0600-\u06FFa-zA-Z]+", raw.lower())
    top3_words = Counter(words).most_common(3)
    return {
        "emails": emails,
        "phones": phones,
        "dates": dates,
        "times": times,
        "courses": courses,
        "fees": fees,
        "total_fees": total_fees,
        "hashtags": hashtags,
        "mentions": mentions,
        "urls": urls,
        "top_words": top3_words,
    }


def normalize_arabic_text(text: str) -> str:
    """
    [Lab 2: re.sub text cleaning & normalization (Part 4 Tasks 4c-4e)]
    Normalizes Egyptian/MSA Arabic text for downstream TF-IDF & Word2Vec:
      1. Convert Arabic-Indic digits (٠١٢٣) -> Western digits (0123)
      2. Remove tashkeel (diacritics) and tatweel (ـ)
      3. Normalize Alef (أ إ آ -> ا), Teh Marbuta (ة -> ه), Alef Maksura (ى -> ي), Waw/Yeh hamza
      4. Collapse elongated characters (مبروووووك -> مبروك, !!! -> !)
      5. Replace URLs & phone numbers with canonical tokens & collapse whitespace
    """
    if not text:
        return ""
    cleaned = text.translate(ARABIC_INDIC_DIGITS)
    cleaned = ARABIC_DIACRITICS_RE.sub("", cleaned)
    cleaned = re.sub(r"[أإآٱ]", "ا", cleaned)
    cleaned = re.sub(r"ة", "ه", cleaned)
    cleaned = re.sub(r"ى", "ي", cleaned)
    cleaned = re.sub(r"ؤ", "و", cleaned)
    cleaned = re.sub(r"ئ", "ي", cleaned)
    cleaned = re.sub(r"ڤ", "ف", cleaned)
    # Collapse 3+ repeated non-digit characters (preserve numbers like 50000 while fixing مبرووووك & !!!)
    cleaned = re.sub(r"([^\d])\1{2,}", r"\1", cleaned)
    # Collapse repeated exclamation marks (Lab 2 Task 4d: !+ -> !)
    cleaned = re.sub(r"!+", "!", cleaned)
    # Replace URLs & phone numbers with canonical tokens for ML models while preserving meaning
    cleaned_ml = URL_RE.sub(" __URL__ ", cleaned)
    cleaned_ml = EGYPTIAN_PHONE_RE.sub(" __PHONE__ ", cleaned_ml)
    cleaned_ml = re.sub(r"\s+", " ", cleaned_ml).strip()
    return cleaned_ml


@dataclass
class RegexAnalysisResult:
    lab_source: str = "Lab 2 — Regular Expressions (re + Counter + show + Mini Extractor)"
    normalized_text: str = ""
    highlighted_text: str = ""
    regex_tokens: List[str] = field(default_factory=list)
    top_words: List[Tuple[str, int]] = field(default_factory=list)
    structured_info: Dict[str, Any] = field(default_factory=dict)
    starts_with_alert_prefix: bool = False
    urls: List[str] = field(default_factory=list)
    suspicious_urls: List[str] = field(default_factory=list)
    phones_in_body: List[str] = field(default_factory=list)
    amounts: List[str] = field(default_factory=list)
    otp_code: Optional[str] = None
    is_legit_otp_pattern: bool = False
    matched_rules: List[str] = field(default_factory=list)
    reasons_ar: List[str] = field(default_factory=list)
    highlighted_spans: List[Dict[str, Any]] = field(default_factory=list)
    regex_risk_score: float = 0.0
    numeric_features: Dict[str, float] = field(default_factory=dict)


class RegexShield:
    """
    [Lab 2 Engine] Fast deterministic Regex extractor, offline shield, and UI span highlighter
    aligned 1:1 with Lab_2.ipynb (`re.findall`, `re.search`, `re.match`, `re.sub`, `re.split`,
    `re.finditer`, `Counter`, `show()`, v4 regex tokenizer, and Final Challenge extractor).
    """

    @staticmethod
    def _is_suspicious_url(url: str) -> bool:
        low = url.lower()
        if any(td in low for td in TRUSTED_DOMAINS):
            return False
        if any(hint in low for hint in SUSPICIOUS_URL_HINTS):
            return True
        # Any unknown external link in an SMS is treated as moderately suspicious
        return True

    def analyze(self, body: str, sender: str = "") -> RegexAnalysisResult:
        res = RegexAnalysisResult()
        raw = body or ""
        res.normalized_text = normalize_arabic_text(raw)

        # Lab 2 Part 4 (`re.match`) — check if message opens with urgent/prize/alert header
        res.starts_with_alert_prefix = bool(
            re.match(r"^(?:مبرو+[كق]|تهانينا|تنبيه|تحذير|عاجل|هام|URGENT|ALERT)", raw.strip(), flags=re.IGNORECASE)
        )

        # Lab 2 Part 6 (`regex_tokenize` v4 + `Counter.most_common(3)`) & Final Challenge Extractor
        res.regex_tokens = regex_tokenize(raw)
        res.structured_info = extract_structured_info(raw)
        res.top_words = res.structured_info["top_words"]

        # 1. Extract URLs (Lab 2 Task 4c & Final Challenge H)
        for m in URL_RE.finditer(raw):
            url = m.group(0).rstrip(".,!?)")
            res.urls.append(url)
            if self._is_suspicious_url(url):
                res.suspicious_urls.append(url)
                res.highlighted_spans.append({
                    "text": url,
                    "start": m.start(),
                    "end": m.start() + len(url),
                    "type": "suspicious_url",
                    "severity": "high",
                })

        # 2. Extract Egyptian mobile numbers inside body (Lab 2 Task 2a & Final Challenge B)
        for m in EGYPTIAN_PHONE_RE.finditer(raw):
            phone = m.group(0)
            res.phones_in_body.append(phone)
            res.highlighted_spans.append({
                "text": phone,
                "start": m.start(),
                "end": m.end(),
                "type": "egyptian_phone",
                "severity": "medium",
            })

        # 3. Extract monetary amounts (Lab 2 Task 2b & Final Challenge F)
        for m in MONEY_AMOUNT_RE.finditer(raw):
            res.amounts.append(m.group(0))

        # 4. Run high-risk scam phrase patterns + Lab 2 `show()` highlighting
        risk = 0.0
        highlighted_preview = raw
        for rule_id, reason_ar, weight, pattern in SCAM_PATTERNS:
            matches = list(pattern.finditer(raw))
            if matches:
                res.matched_rules.append(rule_id)
                res.reasons_ar.append(reason_ar)
                risk += weight
                highlighted_preview, _ = show(pattern, highlighted_preview)
                for m in matches:
                    res.highlighted_spans.append({
                        "text": m.group(0),
                        "start": m.start(),
                        "end": m.end(),
                        "type": rule_id,
                        "severity": "high",
                    })

        if res.suspicious_urls:
            risk += 0.32
            res.reasons_ar.append(f"يحتوي على رابط مشبوه أو مختصر ({res.suspicious_urls[0]})")
            highlighted_preview, _ = show(URL_RE, highlighted_preview)

        res.highlighted_text = highlighted_preview

        if res.phones_in_body and (res.matched_rules or res.amounts):
            risk += 0.16
            res.reasons_ar.append(f"يطلب التواصل أو التحويل عبر رقم موبايل شخصي ({res.phones_in_body[0]})")

        if res.amounts and (res.suspicious_urls or "fake_prize_trigger" in res.matched_rules or "fake_job_easy_money" in res.matched_rules):
            risk += 0.15

        # 5. OTP extraction (for the Blue OTP Card in the Mobile App!)
        has_otp_cue = bool(OTP_CUE_RE.search(raw))
        has_safety_warning = bool(OTP_WARNING_PHRASE_RE.search(raw))
        if has_otp_cue and not res.suspicious_urls and "sensitive_data_request" not in res.matched_rules:
            # Exclude phone numbers from OTP candidates
            body_no_phones = EGYPTIAN_PHONE_RE.sub("", raw)
            otp_match = OTP_CODE_RE.search(body_no_phones)
            if otp_match:
                res.otp_code = otp_match.group(0)
                res.is_legit_otp_pattern = True
                if has_safety_warning:
                    risk = max(0.0, risk - 0.35)

        # Deduplicate spans by (start, end)
        seen_spans = set()
        unique_spans = []
        for sp in sorted(res.highlighted_spans, key=lambda x: x["start"]):
            key = (sp["start"], sp["end"])
            if key not in seen_spans:
                seen_spans.add(key)
                unique_spans.append(sp)
        res.highlighted_spans = unique_spans

        res.regex_risk_score = round(min(1.0, max(0.0, risk)), 4)

        # Numeric feature vector fed into Lab 3 classifier (kept 100% identical for model/API parity)
        res.numeric_features = {
            "has_url": float(len(res.urls) > 0),
            "has_suspicious_url": float(len(res.suspicious_urls) > 0),
            "has_phone_in_body": float(len(res.phones_in_body) > 0),
            "has_money_amount": float(len(res.amounts) > 0),
            "scam_rule_count": float(len(res.matched_rules)),
            "has_sensitive_req": float("sensitive_data_request" in res.matched_rules),
            "has_prize_trigger": float("fake_prize_trigger" in res.matched_rules),
            "has_urgency_threat": float("urgency_threat" in res.matched_rules),
            "has_wallet_mistake": float("wallet_mistake_scam" in res.matched_rules),
            "is_legit_otp_pattern": float(res.is_legit_otp_pattern),
            "regex_risk_score": float(res.regex_risk_score),
        }
        return res
