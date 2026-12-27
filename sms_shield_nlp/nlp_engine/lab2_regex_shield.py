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

# Arabic/English Protective Negation & Anti-Scam Advisory Patterns
# Used for Clause-Level Contextual Negation Scope + Intent Classification
NEGATION_SCOPE_RE = re.compile(
    r"(?:لا\s*(?:تشارك\w*|ترسل\w*|تبعت\w*|تعط\w*|تقد[مّ]\w*|تضغط\w*|تستجيب\w*|تفصح\w*|تقول\w*|تقم\s*ب(?:مشارك\w*|إرسال|ارسال)|تقوم\s*ب(?:إرسال|ارسال|مشارك\w*))|حافظ\s*عل[ىي]\s*سري[ةه]|"
    r"(?:عدم|تجن[بّ]|ممنوع|احذر\s*(?:من)?|إياك|اياك|اوع[ىي]|أوع[ىي])\s*(?:مشارك[ةه]|إرسال|ارسال|إعطاء|اعطاء|الضغط|تقديم|إدخال|ادخال)|"
    r"(?:لن|لا)\s*(?:يطلب\w*|نطلب\w*|تطلب\w*|يس[اأ]ل\w*|نس[اأ]ل\w*)|"
    r"(?:متبعتش|مترسلش|متشاركش|متديش|ما\s*تشاركش|ما\s*تبعتش|مش\s*بيطلب|(?<![\u0600-\u06FF])(?:اوع[ىي]|أوع[ىي]|بلاش)\s*(?:ت[دض]ي|تبعت|ترسل|تقول|تشارك)\w*|(?<![\u0600-\u06FF])ما?\s*(?:تدي|تدّي|تضغط|تفتح|تدخل|تبعت|تقول)\w*|عمره[اا]?\s*ما\s*(?:هيطلب|هتطلب|يطلب|بيطلب)|امسح\w*|مت(?:فتح|دخل|ضغط)\w*|ماتضغطش|متفتحش)|"
    r"(?:never\s*share|do\s*not\s*share|don't\s*share|will\s*never\s*ask|never\s*send))",
    re.IGNORECASE,
)

SECURITY_ADVISORY_RE = re.compile(
    r"(?:تنبيه\s*[اأ]مني|تحذير\s*[اأ]مني|[إا]شعار\s*[اأ]مني|توعي[ةه]\s*[اأ]مني[ةه]|نصيح[ةه]\s*[اأ]مني[ةه]|[إا]رشاد\s*[اأ]مني|"
    r"حفاظ[اًًا]*\s*عل[ىي]\s*[اأ]مان|للحفاظ\s*عل[ىي]\s*(?:سري[ةه]|[اأ]مان)|"
    r"هذه\s*الرسائل\s*مزيف|لا\s*ينبغي\s*اتباع\s*التعليمات|يرج[ىي]\s*تجاهل\s*هذه\s*الرسائل|انتشرت\s*(?:مؤخر[اًًا]*\s*)?رسائل\s*(?:نصي[ةه]|احتيالي[ةه])|"
    r"يحذر\s*(?:البنك|الشرك[ةه]|فودافون|الجهاز).{0,55}رسائل|في\s*رسايل\s*نصب\s*منتشر[ةه]|حافظ\s*عل[ىي]\s*سري[ةه]|"
    r"تنبيهكم\s*[إا]ل[ىي]\s*انتشار\s*رسائل|"
    r"(?:البنك|الشرك[ةه]|فودافون|إنستاباي|انستاباي|الهيئ[ةه]|موظفو\s*البنك)\s*(?:لن|لا)\s*(?:يطلب\w*|تطلب\w*)|"
    r"لا\s*تشارك\w*.{0,50}(?:رقم\s*البطاق|الرقم\s*السري|كود|رمز|OTP|بيانات)|"
    r"عدم\s*مشارك[ةه].{0,50}(?:رقم\s*البطاق|الرقم\s*السري|كود|رمز|OTP|بيانات))",
    re.IGNORECASE,
)

# Quoted-example & 3rd-person reported-scam patterns (Stage 5 Context & Quotation Awareness)
QUOTED_SPAN_RE = re.compile(r"""(?:["“«][^"”»]{5,260}["”»]|'[^']{8,260}'|(?<=نصها\s)\([^)]{5,260}\))""")
REPORTED_SCAM_INTRO_RE = re.compile(
    r"(?:تحمل\s*عبارات\s*مثل|عبارات\s*مثل|تقول\s*الرسال[ةه]|نصها\s*:|بتقول\s*:?|"
    r"رسائل\s*(?:نصي[ةه]\s*)?(?:احتيالي[ةه]|نصب|مزيف[ةه])\s*(?:تطلب|تحمل|تقول|تدّ?عي))",
    re.IGNORECASE,
)
SOFT_CONSEQUENCE_RE = re.compile(
    r"(?:قد\s*يتطلب\s*ال[أا]مر\s*[إا]عاد[ةه]\s*تفعيل(?:\s*بعض\s*الخدمات(?:\s*المصرفي[ةه])?)?|"
    r"لضمان\s*عدم\s*ت[أا]ثر\s*حسابك\w*(?:\s*ب[إا]جراءات\s*الحماي[ةه](?:\s*الجديد[ةه])?)?|"
    r"تجنب[اًًا]*\s*لت[أا]ثر\s*الخدمات)",
    re.IGNORECASE,
)

CLAUSE_BOUNDARY_RE = re.compile(r"[.!؟?\n:،]")

# Contrastive pivots: negation BEFORE a pivot does not protect what comes AFTER it (advisory-hijack guard)
CONTRAST_PIVOT_RE = re.compile(
    r"(?<![\u0600-\u06FFa-zA-Z])(?:لكن|ولكن|بس|إلا\s*أن|الا\s*ان|غير\s*أن|غير\s*ان|ومع\s*ذلك|رغم\s*ذلك|however|but)(?![\u0600-\u06FFa-zA-Z])",
    re.IGNORECASE,
)

# Warning ABOUT scam messages (reported speech / friend advice) — not a scam itself
META_WARNING_RE = re.compile(
    r"(?:(?:خلي\s*بالك|احذر|انتبه|حذار|تحذير|اوع[ىي]|يحذر\s*(?:البنك|الشرك[ةه]))[^.!؟\n]{0,70}(?:رسائل|رسايل|رسالة|نصب|احتيال|نصابين|مكالم\w*)|"
    r"في\s*رسايل\s*نصب\s*منتشر[ةه]|"
    r"(?:رسائل|رسايل|رسالة)\s*(?:نصب|احتيال)[^.!؟\n]{0,80}(?:امسح\w*|متفتح\w*|متدخل\w*|ماتضغط\w*|متضغط\w*|ماتفتح\w*|تجاهل\w*|تتعامل\w*))",
    re.IGNORECASE,
)


def _after_last_pivot(segment: str) -> str:
    last = None
    for m in CONTRAST_PIVOT_RE.finditer(segment):
        last = m
    return segment[last.end():] if last else segment


def _is_in_quoted_warning(text: str, match_start: int, match_end: int, quoted_ranges: List[Tuple[int, int]], has_warning_ctx: bool) -> bool:
    """
    [Stage 5: Quotation & Reported-Speech Awareness]
    Returns True if a scam-phrase match appears strictly inside a quoted example ("..." / «...»)
    or a 3rd-person description of scam messages ('رسائل احتيالية تطلب من العملاء ...')
    within a security warning — NOT an imperative instruction directed at the reader.
    """
    if not has_warning_ctx:
        return False
    for qs, qe in quoted_ranges:
        if qs <= match_start and match_end <= qe:
            return True
    prefix = text[:match_start]
    sent_breaks = [m.end() for m in re.finditer(r"[.!؟?\n]", prefix)]
    sent_start = sent_breaks[-1] if sent_breaks else 0
    local_sent = _after_last_pivot(prefix[sent_start:])
    if REPORTED_SCAM_INTRO_RE.search(local_sent):
        return True
    return False


def _is_negated_in_clause(text: str, match_start: int) -> bool:
    """
    [Contextual Negation Detection]
    Inspects the clause immediately preceding `match_start` (plus a 2-sentence protective
    context window for anti-scam advisories like 'لا تشارك ... البنك لن يطلب منك').
    Returns True if the matched credential/OTP mention is inside a NEGATED or PROTECTIVE warning!
    """
    prefix = text[:match_start]
    # Look back to the start of the current sentence (period/question/exclamation/newline)
    sent_breaks = [m.end() for m in re.finditer(r"[.!؟?\n]", prefix)]
    sent_start = sent_breaks[-1] if sent_breaks else 0
    local_sent = _after_last_pivot(prefix[sent_start:])
    if NEGATION_SCOPE_RE.search(local_sent):
        return True
    # Also check immediate trailing negation (e.g. "كود OTP لا تشاركه مع أحد")
    trailing = text[match_start : min(len(text), match_start + 55)]
    if re.search(r"(?:لا\s*تشارك|لا\s*تقم\s*بمشارك|عدم\s*مشارك|ممنوع\s*مشارك|لن\s*يطلب|لا\s*يطلب|never\s*share)", trailing, re.IGNORECASE):
        return True
    return False


# High-risk semantic trigger patterns (with strict Arabic word boundaries + formal MSA + per-span labels)
# Tuple: (rule_id, reason_ar, span_label_ar, weight, compiled_regex)
SCAM_PATTERNS: List[Tuple[str, str, str, float, re.Pattern]] = [
    (
        "otp_theft_request",
        "[المؤشر الأخطر] طلب مشاركة أو إرسال كود التحقق السري (OTP) — مؤشر احتيال شديد الخطورة",
        "طلب رمز تحقق سري (OTP) — المؤشر الأخطر",
        0.58,
        re.compile(
            r"(?:(?<![\u0600-\u06FFa-zA-Z])(?:إرسال|ارسال|ابعت|أرسل|ارسل|شارك|قولنا|قولي|املي|مليهولي|ابعتلي|ابعتلنا)(?![\u0600-\u06FFa-zA-Z]).{0,55}(?:كود|رمز|الرمز|الكود)\s*(?:OTP|التحقق|التفعيل|التأكيد|الامان|الأمان|واتساب)|"
            r"(?:كود|رمز)\s*(?:OTP|التحقق|التفعيل)\s*(?:المرسل\s*(?:إليك|اليك|لك)|اللي\s*(?:وصلك|هتوصلك|هيجيلك|جالك))|"
            r"(?:الارقام|الأرقام|الرمز|الكود)\s*اللي\s*(?:هتوصلك|وصلتك|وصلك|هيجيلك|جالك)|كود\s*واتساب\s*6|"
            r"(?:[6٦]|ست)\s*[اأ]رقام.{0,55}(?:ابعت\w*|ارسل\w*|أرسل\w*|قول\w*|هات\w*|تمل\w*|مل[يى]\w*)|"
            r"(?:ابعت\w*|ارسل\w*|أرسل\w*|قول\w*|هات\w*|تمل\w*|مل[يى]\w*).{0,55}(?:[6٦]|ست)\s*[اأ]رقام)",
            re.IGNORECASE,
        ),
    ),
    (
        "fake_prize_trigger",
        "ادعاء بالفوز بجائزة أو مكافأة مالية غير متوقعة",
        "جائزة غير متوقعة",
        0.38,
        re.compile(
            r"(?:مبرو+[كق]\s*(?:كسبت?(?!\s*(?:المنح[ةه]|الماتش|المباراه|المباراة|القضي[ةه]|الدعوى|الجول|الجائزه\s*الاولى\s*في\s*المدرس))|فزت|ربحت?)|mabrook?\s*(?:kesebt|kasabt|fezt|rebe7t)|kasab(?:t)?\s*(?:gayza|gaiza|\d+)|تهانينا.{0,20}(?:كسبت?|فزت|فاز|ربحت?)|تم\s*اختيار(?:ك|رقمك)(?:\s*(?:للحصول\s*عل[ىي]|للفوز(?:\s*بـ?)?))?(?:\s*(?:مكاف[اأ][ةه]|جائز[ةه]|جايز[ةه]|هدي[ةه])(?:\s*\d[\d,\.]*\s*(?:جنيه|جنية|دولار|ريال)?)?)?|مسابق[ةه]\s*الحلم|(?:كسبت?|ربحت?)\s*(?:جائز[ةه]|جايز[ةه]|مكاف[اأ][ةه]|هدي[ةه]|ايفون|آيفون|\d+)|مكاف[اأ][ةه]\s*(?:مالي[ةه]\s*)?(?:فوري[ةه]\s*)?\d[\d,\.]*\s*(?:جنيه|جنية|دولار|ريال)?|استلام\s*(?:الجائز[ةه]|المكاف[اأ][ةه]|الهدي[ةه]))",
            re.IGNORECASE,
        ),
    ),
    (
        "sensitive_data_request",
        "طلب بيانات بنكية أو شخصية حساسة (رقم البطاقة / الكارت / CVV / الرقم القومي)",
        "طلب بيانات حساسة",
        0.48,
        re.compile(
            r"(?:(?:raqam|rakam)\s*el\s*(?:kart|card|bitaqa|pin|serry)|dakhal\s*(?:raqam|rakam)|رقم\s*(?:الكارت|البطاق[ةه]|بطاقتك(?:\s*(?:الشخصي[ةه]|البنكي[ةه]))?|كارتك)|بيانات\s*(?:الكارت|البطاق[ةه]|بطاقتك)|cvv|pin\s*المحفظ[ةه]|الرقم\s*السري|الرقم\s*القومي|صور[ةه]\s*البطاق[ةه]|الـ?\s*16\s*رقم|تاريخ\s*الانتهاء|(?<![\u0600-\u06FFa-zA-Z])(?:إرسال|ارسال|ابعت|أرسل|ارسل|تقديم)\s*(?:رقم\s*)?(?:بطاقتك(?:\s*(?:الشخصي[ةه]|البنكي[ةه]))?|بياناتك|كارتك)|ت[اأ]كيد\s*(?:الارقام|الأرقام|بياناتك|هويتك|بيانات\s*الكارت))",
            re.IGNORECASE,
        ),
    ),
    (
        "urgency_threat",
        "أسلوب ضغط زمني واستعجال أو تهديد بإيقاف الحساب أو إلغاء المكافأة",
        "استعجال وضغط نفسي",
        0.34,
        re.compile(
            r"(?:تم\s*(?:ايقاف|إيقاف|تعليق|تجميد)\s*(?:بطاقتك|حسابك|محفظتك)|سيتم\s*(?:تجميد|ايقاف|إيقاف|اغلاق|إغلاق|فصل|تعطيل|الغاء|إلغاء|حذف)(?:\s*(?:الحساب|البطاق[ةه]|الجائز[ةه]|المكاف[اأ][ةه]))?|معرض\s*لل[اإ]غلاق|خلال\s*(?:ساعتين|\d+\s*(?:دقيق[ةه]|دقايق|دقائق|ساع[ةه]|ساعات)|ساعات)(?:\s*قبل\s*(?:إلغاء|الغاء|انتهاء)\s*(?:المكاف[اأ][ةه]|الجائز[ةه]|العرض|المهل[ةه]))?|قبل\s*(?:ال[اإ]يقاف|(?:إلغاء|الغاء)\s*(?:المكاف[اأ][ةه]|الجائز[ةه]|العرض|الطلب)|انتهاء\s*(?:المهل[ةه]|العرض|الوقت))|تحديث\s*البيانات|حدث\s*بياناتك|(?:card|account)\s*(?:is\s*|has\s*been\s*)?(?:temporarily\s*)?(?:suspended|blocked|locked)|hatetwa2af|etwa2af|verify(?:ing)?\s*(?:now|immediately|your\s*(?:account|card|credentials|identity))|(?:بسبب\s*)?(?:نشاط|حرك[ةه])\s*غير\s*معتاد[ةه]?|محاول[ةه]\s*(?:دخول|سحب|شراء)\s*(?:غير\s*مصرح|مشبوه))",
            re.IGNORECASE,
        ),
    ),
    (
        "wallet_mistake_scam",
        "حيلة التحويل بالخطأ على المحفظة الإلكترونية وطلب الإرجاع",
        "حيلة تحويل بالغلط",
        0.45,
        re.compile(
            r"(?:حولت(?:لك|هم).{0,25}بالغلط|تحويل.{0,25}بالغلط|رجعهم\s*عل[ىي]|ابعتهم(?:لي)?\s*تاني|حولهم(?:لي)?\s*(?:سريع|تاني))",
            re.IGNORECASE,
        ),
    ),
    (
        "upfront_fee_scam",
        "طلب دفع رسوم أو تحويل رصيد لاستلام جائزة أو وظيفة أو شحنة",
        "طلب رسوم مسبقة",
        0.36,
        re.compile(
            r"(?:رسوم\s*(?:اداري[ةه]|إداري[ةه]|تخليص|جمارك|تسجيل|ت[اأ]مين|فتح\s*الملف)|ابعت\s*رصيد|حول\s*رسوم|ادفع\s*(?:\d+|فورا|فوراً)|rosoom\s*(?:tasgeel|sha7n|idareya|edareya))",
            re.IGNORECASE,
        ),
    ),
    (
        "fake_job_easy_money",
        "وعد بربح سريع أو شغل من البيت بمقابل مبالغ فيه",
        "وعد ربح سريع وهمي",
        0.35,
        re.compile(
            r"(?:دخل\s*يومي|ربح\s*(?:مضمون|فوري)|ضاعف\s*فلوسك|لايكات\s*عل[ىي]\s*(?:تيك\s*توك|يوتيوب)|ارباح\s*يومي[ةه]|مرتب\s*\d+\s*جنيه\s*(?:يومي|اسبوعي)|تداول\s*(?:عملات|كريبتو|الكريبتو)|راتب\s*يومي|عمل\s*(?:اون|أون)لاين\s*من\s*(?:المنزل|البيت)|قرض\s*فوري.{0,25}بدون\s*ضامن|منح[ةه]\s*العمال[ةه]|اربح\s*يومي[اًًا]*|مهام\s*لايكات|\bUSDT\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "attached_form_phishing",
        "طلب مراجعة أو استكمال بيانات الحساب عبر صفحة أو نموذج تحقق مرفق غير محدد المصدر — نمط تصيد هادئ",
        "طلب تحقق عبر صفحة/نموذج مرفق",
        0.44,
        re.compile(
            r"(?:(?:عبر|من\s*خلال|بواسطة)\s*(?:صفح[ةه]|نموذج|استمار[ةه]|رابط)\s*(?:التحقق|التحديث|التأكيد|التاكيد|المراجع[ةه])\s*(?:المرفق[ةه]?|التالي[ةه]?|أدناه|ادناه|المشار)|"
            r"(?:صفح[ةه]|نموذج|استمار[ةه])\s*(?:التحقق|التحديث|التأكيد|التاكيد)\s*(?:المرفق[ةه]?|التالي[ةه]?|أدناه|ادناه)|"
            r"(?:استكمال|إتمام|اتمام|مراجع[ةه]|تحديث)\s*(?:بيانات\s*(?:الحساب|حسابك\w*)|إجراءات\s*التحقق).{0,70}(?:صفح[ةه]|نموذج|استمار[ةه]|رابط)\s*(?:التحقق|التحديث|المرفق|التالي))",
            re.IGNORECASE,
        ),
    ),
    (
        "impersonation_emergency_transfer",
        "انتحال شخصية قريب في موقف طارئ لطلب تحويل أموال عاجل",
        "طلب تحويل طارئ (انتحال قريب)",
        0.45,
        re.compile(
            r"(?:(?:رقمي|موبايلي|تليفوني|محفظتي|حسابي)\s*(?:القديم\s*)?(?:اتسرق|اتقفل|ضاع|اتهكر)\w*|"
            r"(?:انا|أنا)\s*(?:اخوك|أخوك|ابنك|بنتك|صاحبك|اختك|أختك|ابن\s*عمك).{0,60}(?:حول\w*|ابعت\w*)|"
            r"حول(?:لي|ي)\s*\d[\d,\.]*\s*(?:جنيه|جنية)?.{0,40}(?:بسرعة|بسرعه|ضروري|حالا|حالاً|دلوقتي))",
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
    # Collapse spaced single-letter Arabic obfuscation (e.g. "ف و د ا ف و ن" -> "فودافون")
    cleaned = re.sub(r"(?<![\u0600-\u06FF])([\u0600-\u06FF](?:\s+[\u0600-\u06FF]){2,})(?![\u0600-\u06FF])", lambda m: re.sub(r"\s+", "", m.group(1)), cleaned)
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
    url_analysis: List[Dict[str, Any]] = field(default_factory=list)
    phones_in_body: List[str] = field(default_factory=list)
    amounts: List[str] = field(default_factory=list)
    otp_code: Optional[str] = None
    is_legit_otp_pattern: bool = False
    is_security_advisory: bool = False
    negation_detected: bool = False
    quoted_scam_detected: bool = False
    advisory_hijack_detected: bool = False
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
    def _extract_host(url: str) -> str:
        s = re.sub(r"^https?://", "", (url or "").strip(), flags=re.IGNORECASE)
        host = s.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0].lower()
        return host.split(":", 1)[0]

    @classmethod
    def _is_suspicious_url(cls, url: str) -> bool:
        host = cls._extract_host(url)
        if any(host == td or host.endswith("." + td) for td in TRUSTED_DOMAINS):
            return False
        if any(hint in url.lower() for hint in SUSPICIOUS_URL_HINTS):
            return True
        return True

    @classmethod
    def _analyze_url(cls, url: str) -> Dict[str, Any]:
        host = cls._extract_host(url)
        parts = host.split(".") if host else []
        tld = "." + parts[-1] if len(parts) >= 2 else ""
        is_official = any(host == td or host.endswith("." + td) for td in TRUSTED_DOMAINS)
        is_shortener = any(sh in host for sh in ("bit.ly", "tinyurl.com", "cutt.ly", "shorturl.at", "t.co", "rb.gy", "is.gd"))
        high_risk_tld = tld in (".xyz", ".top", ".site", ".club", ".online", ".info", ".click", ".vip")

        spoofed_brand = None
        brand_tokens = {
            "vodafone": "فودافون مصر (Vodafone)",
            "orange": "أورانج مصر (Orange)",
            "etisalat": "اتصالات مصر (e&)",
            "instapay": "إنستاباي (InstaPay)",
            "cib": "البنك التجاري الدولي (CIB)",
            "nbe": "البنك الأهلي المصري",
            "banquemisr": "بنك مصر",
            "misr-bank": "بنك مصر",
            "eg-post": "البريد المصري",
            "egyptpost": "البريد المصري",
        }
        if not is_official:
            for tok, brand_name in brand_tokens.items():
                if tok in host:
                    spoofed_brand = brand_name
                    break

        if is_official:
            risk_reason = "نطاق رسمي موثوق"
        elif spoofed_brand:
            risk_reason = f"دومين ينتحل اسم ({spoofed_brand}) على نطاق غير رسمي ({tld or host})"
        elif is_shortener:
            risk_reason = f"رابط مختصر يخفي الوجهة الحقيقية ({host})"
        elif high_risk_tld:
            risk_reason = f"نطاق خارجي غير معتاد عالي الخطورة ({tld})"
        else:
            risk_reason = f"رابط خارجي غير موثّق ({host})"

        return {
            "url": url,
            "host": host,
            "tld": tld,
            "is_official": is_official,
            "is_suspicious": not is_official,
            "is_shortener": is_shortener,
            "spoofed_brand": spoofed_brand,
            "risk_reason_ar": risk_reason,
        }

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

        # 1. Extract URLs + Independent Domain Forensics (Lab 2 Task 4c & Final Challenge H)
        for m in URL_RE.finditer(raw):
            url = m.group(0).rstrip(".,!?)")
            res.urls.append(url)
            uinfo = self._analyze_url(url)
            res.url_analysis.append(uinfo)
            if uinfo["is_suspicious"]:
                res.suspicious_urls.append(uinfo["url"])
                res.highlighted_spans.append({
                    "text": url,
                    "start": m.start(),
                    "end": m.start() + len(url),
                    "type": "suspicious_url",
                    "label_ar": "رابط مشبوه / دومين مزيف" if uinfo["spoofed_brand"] else "رابط خارجي مشبوه",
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
                "label_ar": "رقم موبايل شخصي",
                "severity": "medium",
            })

        # 3. Extract monetary amounts (Lab 2 Task 2b & Final Challenge F)
        for m in MONEY_AMOUNT_RE.finditer(raw):
            res.amounts.append(m.group(0))

        # 4. Run high-risk scam phrase patterns WITH Stage 5 Context, Quotation & Negation Guard!
        risk = 0.0
        highlighted_preview = raw
        res.negation_detected = bool(NEGATION_SCOPE_RE.search(raw))
        has_advisory_cue = bool(SECURITY_ADVISORY_RE.search(raw))
        meta_warning = bool(META_WARNING_RE.search(raw)) and not res.suspicious_urls
        quoted_ranges = [(m.start(), m.end()) for m in QUOTED_SPAN_RE.finditer(raw)]
        has_warning_ctx = has_advisory_cue or meta_warning

        for rule_id, reason_ar, span_label_ar, weight, pattern in SCAM_PATTERNS:
            matches = list(pattern.finditer(raw))
            # Stage 5a: Quotation & Reported-Speech Filter (never flag quoted scam examples inside a warning!)
            if matches and has_warning_ctx and rule_id != "attached_form_phishing":
                non_quoted = []
                for m in matches:
                    if _is_in_quoted_warning(raw, m.start(), m.end(), quoted_ranges, has_warning_ctx):
                        res.quoted_scam_detected = True
                        continue
                    non_quoted.append(m)
                matches = non_quoted

            # Stage 5b: Contextual Negation Filter: NEVER flag negated protective warnings
            # (e.g. "لا تشارك رقم البطاقة أو الرقم السري أو كود OTP — البنك لن يطلب منك هذه البيانات")!
            if matches and rule_id in ("otp_theft_request", "sensitive_data_request", "urgency_threat"):
                non_negated = []
                for m in matches:
                    if _is_negated_in_clause(raw, m.start()):
                        res.negation_detected = True
                        continue
                    # In a clear security-advisory sentence with NO links and NO imperative send verb,
                    # mentions of "النشاط غير المعتاد" or "تحديث البيانات" as educational warnings are safe
                    if has_advisory_cue and not res.suspicious_urls and rule_id in ("sensitive_data_request", "urgency_threat"):
                        local_before = _after_last_pivot(raw[max(0, m.start() - 45) : m.start()])
                        if NEGATION_SCOPE_RE.search(local_before) or re.search(r"(?:عند\s*وجود|في\s*حال|احذر\s*من|لتفادي|حفاظ)", local_before, re.IGNORECASE):
                            continue
                    non_negated.append(m)
                matches = non_negated
            if matches and meta_warning and rule_id in ("fake_prize_trigger", "urgency_threat"):
                res.negation_detected = True
                matches = []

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
                        "label_ar": span_label_ar,
                        "severity": "critical" if rule_id == "otp_theft_request" else "high",
                    })

        # Stage 5c: Highlight soft service consequence ONLY when paired with attached_form_phishing or suspicious URL
        if "attached_form_phishing" in res.matched_rules or res.suspicious_urls:
            for m in SOFT_CONSEQUENCE_RE.finditer(raw):
                res.highlighted_spans.append({
                    "text": m.group(0),
                    "start": m.start(),
                    "end": m.end(),
                    "type": "soft_pressure",
                    "label_ar": "ضغط هادئ بتأثر الخدمات",
                    "severity": "medium",
                })

        # Stage 5d: Advisory Hijack Detection (starts with real security warning, ends with live CTA / form / OTP / URL)
        has_live_attack_cta = bool(res.suspicious_urls) or any(
            r in res.matched_rules for r in ("otp_theft_request", "sensitive_data_request", "attached_form_phishing")
        )
        if has_warning_ctx and has_live_attack_cta:
            res.advisory_hijack_detected = True
            res.is_security_advisory = False
            res.reasons_ar.append(
                "نمط خداع مزدوج (Advisory Hijack): تبدأ الرسالة بتحذير أمني لكسب الثقة، ثم تطلب تنفيذ إجراء أو مراجعة بيانات عبر نموذج أو رابط غير موثّق"
            )
        # Protective Security Advisory Intent: explicit anti-scam warning with ZERO live attack red flags
        elif ((has_advisory_cue and (res.negation_detected or res.quoted_scam_detected)) or meta_warning) and not res.suspicious_urls and not res.matched_rules and not res.phones_in_body:
            res.is_security_advisory = True
            risk = 0.0

        if res.suspicious_urls:
            risk += 0.32
            res.reasons_ar.append(f"يحتوي على رابط مشبوه أو مختصر ({res.suspicious_urls[0]})")
            highlighted_preview, _ = show(URL_RE, highlighted_preview)

        res.highlighted_text = highlighted_preview

        if res.phones_in_body and res.matched_rules:
            risk += 0.16
            res.reasons_ar.append(f"يطلب التواصل أو التحويل عبر رقم موبايل شخصي ({res.phones_in_body[0]})")

        if res.amounts and (res.suspicious_urls or "fake_prize_trigger" in res.matched_rules or "fake_job_easy_money" in res.matched_rules):
            risk += 0.15

        # 5. OTP extraction (for the Blue OTP Card in the Mobile App!)
        # Exclude Egyptian 5-digit hotlines (19xxx/16xxx/15xxx) & security advisories without explicit OTP delivery!
        has_otp_cue = bool(OTP_CUE_RE.search(raw))
        has_safety_warning = bool(OTP_WARNING_PHRASE_RE.search(raw))
        has_explicit_otp_delivery = bool(re.search(r"(?:(?:هو|هي|is|:)\s*\d{4,8}\b|\b\d{4,8}\s*(?:وصالح|صالح|valid))", raw, re.IGNORECASE))
        if (
            has_otp_cue
            and not res.quoted_scam_detected
            and not (res.is_security_advisory and not has_explicit_otp_delivery)
            and not res.suspicious_urls
            and "sensitive_data_request" not in res.matched_rules
            and "otp_theft_request" not in res.matched_rules
        ):
            # Exclude phone numbers, monetary amounts, and Egyptian 5-digit hotlines (19xxx/16xxx/15xxx)
            body_clean_otp = MONEY_AMOUNT_RE.sub("", EGYPTIAN_PHONE_RE.sub("", raw))
            body_clean_otp = re.sub(r"(?<!\d)(?:19|16|15)\d{3}(?!\d)", "", body_clean_otp)
            otp_match = OTP_CODE_RE.search(body_clean_otp)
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
            "has_sensitive_req": float("sensitive_data_request" in res.matched_rules or "otp_theft_request" in res.matched_rules),
            "has_prize_trigger": float("fake_prize_trigger" in res.matched_rules),
            "has_urgency_threat": float("urgency_threat" in res.matched_rules),
            "has_wallet_mistake": float("wallet_mistake_scam" in res.matched_rules),
            "is_legit_otp_pattern": float(res.is_legit_otp_pattern),
            "regex_risk_score": float(res.regex_risk_score),
        }
        return res
