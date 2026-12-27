"""
==============================================================================
MODULE 2: TEXT INSPECTOR, NLTK TOKENIZER, SPACY POS/NER & IMPERSONATION CHECKER
==============================================================================
[USED FROM: Lab 1 — Exploring Natural Language with Python (Lab_1.ipynb)]
Exact libraries, functions, and concepts applied directly from Lab 1:
  - Libraries: `re`, `math`, `string`, `collections.Counter`,
    `nltk` (`from nltk.tokenize import word_tokenize, sent_tokenize` with
    `punkt` & `punkt_tab`), `spacy` (`spacy.load("en_core_web_sm")`,
    `spacy.blank("ar")` + `EntityRuler`, `spacy.explain(ent.label_)`)
  - Task 1 (Text statistics): `len(text)`, `word_count`, `first_word`,
    `last_word`, `unique_word_count`, `longest_word`, punctuation & digit density
  - Task 2 & 3 (NLTK Tokenization): `word_tokenize(text)`, `sent_tokenize(text)`,
    and `avg_tokens_per_sentence`
  - Task 4 (spaCy POS Tagging): `doc = nlp(text)`, `token.pos_`, `token.tag_`,
    extracting `nouns` (`NOUN`/`PROPN`), `verbs` (`VERB`), `adjectives` (`ADJ`)
  - Task 5 & Final Challenge (`mini_nlp_inspector`):
      * Part A — Text Statistics
      * Part B — Word Tokens
      * Part C — Named Entities (`PERSON`, `ORG`, `GPE`/`LOC`, `DATE`, `MONEY`)
        with `spacy.explain(ent.label_)` meanings
      * Part D — POS Analysis
  - Project Extension: Arabic/Egyptian `spacy.blank("ar")` + `EntityRuler` ORG
    NER + Sender-vs-Entity Impersonation Detection (catches personal 010/011/
    012/015 numbers pretending to be Egyptian banks, wallets, or gov agencies!)
==============================================================================
"""

from __future__ import annotations

import math
import re
import string
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
import spacy

from .lab2_regex_shield import EGYPTIAN_PHONE_RE, normalize_arabic_text


# Arabic/Egyptian Named Entity Lexicon (registered into spaCy's EntityRuler!)
# Strictly separates E-Wallets ("فودافون كاش") from Telecom Brands ("فودافون مصر")
# and carries official domains + spoof tokens for independent Domain-vs-Brand Verification.
OFFICIAL_ENTITIES_LEXICON: Dict[str, Dict[str, object]] = {
    "البنك الأهلي المصري": {
        "aliases": ["البنك الاهلي", "الاهلي المصري", "الاهلي نت", "nbe", "national bank of egypt", "البنك الاهلى"],
        "official_senders": {"nbe", "alahly", "nbe-eg"},
        "official_domains": ("nbe.com.eg",),
        "domain_tokens": ("nbe", "alahly"),
        "entity_type": "BANK",
    },
    "بنك مصر": {
        "aliases": ["بنك مصر", "banquemisr", "banque misr", "bm online"],
        "official_senders": {"banquemisr", "bm", "bankmisr"},
        "official_domains": ("banquemisr.com",),
        "domain_tokens": ("banquemisr", "misr-bank", "bankmisr"),
        "entity_type": "BANK",
    },
    "البنك التجاري الدولي (CIB)": {
        "aliases": ["بنك cib", "التجاري الدولي", "cib mobile", "cib"],
        "official_senders": {"cib", "cib-eg", "cibegypt"},
        "official_domains": ("cibeg.com",),
        "domain_tokens": ("cib",),
        "entity_type": "BANK",
    },
    "بنك القاهرة": {
        "aliases": ["بنك القاهره", "banque du caire", "bdc"],
        "official_senders": {"bdc", "banqueducaire"},
        "official_domains": ("bdc.com.eg",),
        "domain_tokens": ("banqueducaire", "bdc"),
        "entity_type": "BANK",
    },
    "البنك المركزي المصري": {
        "aliases": ["البنك المركزي", "central bank of egypt", "cbe"],
        "official_senders": {"cbe", "cbe-eg"},
        "official_domains": ("cbe.org.eg",),
        "domain_tokens": ("cbe", "centralbank"),
        "entity_type": "BANK",
    },
    "بنك QNB": {
        "aliases": ["بنك qnb", "qnb", "قطر الوطني"],
        "official_senders": {"qnb", "qnbalahli"},
        "official_domains": ("qnb.com.eg", "qnbalahli.com"),
        "domain_tokens": ("qnb",),
        "entity_type": "BANK",
    },
    "فودافون كاش": {
        "aliases": ["فودافون كاش", "فودفون كاش", "vodafone cash", "vf cash"],
        "official_senders": {"vodafone", "vfcash", "vf-cash"},
        "official_domains": ("vodafone.com.eg",),
        "domain_tokens": ("vodafone", "vfcash"),
        "entity_type": "WALLET",
    },
    "فودافون مصر (Vodafone)": {
        "aliases": ["فودافون مصر", "فودافون", "فودفون", "ana vodafone", "vodafone"],
        "official_senders": {"vodafone", "vodafone-eg"},
        "official_domains": ("vodafone.com.eg",),
        "domain_tokens": ("vodafone",),
        "entity_type": "TELECOM",
        "skip_if_present": "فودافون كاش",
    },
    "أورانج كاش": {
        "aliases": ["اورانج كاش", "اورنج كاش", "orange cash"],
        "official_senders": {"orange", "orangecash"},
        "official_domains": ("orange.eg",),
        "domain_tokens": ("orange",),
        "entity_type": "WALLET",
    },
    "أورانج مصر (Orange)": {
        "aliases": ["اورانج", "اورنج", "my orange", "orange"],
        "official_senders": {"orange", "orange-eg"},
        "official_domains": ("orange.eg",),
        "domain_tokens": ("orange",),
        "entity_type": "TELECOM",
        "skip_if_present": "أورانج كاش",
    },
    "اتصالات كاش": {
        "aliases": ["اتصالات كاش", "etisalat cash", "e& cash"],
        "official_senders": {"etisalat", "e&", "etisalatcash"},
        "official_domains": ("etisalat.eg", "eand.com.eg"),
        "domain_tokens": ("etisalat",),
        "entity_type": "WALLET",
    },
    "اتصالات مصر (e&)": {
        "aliases": ["اتصالات مصر", "my etisalat", "etisalat"],
        "official_senders": {"etisalat", "e&"},
        "official_domains": ("etisalat.eg", "eand.com.eg"),
        "domain_tokens": ("etisalat",),
        "entity_type": "TELECOM",
        "skip_if_present": "اتصالات كاش",
    },
    "إنستاباي (InstaPay)": {
        "aliases": ["انستاباي", "انستا باي", "instapay"],
        "official_senders": {"instapay"},
        "official_domains": ("instapay.eg",),
        "domain_tokens": ("instapay",),
        "entity_type": "WALLET",
    },
    "البريد المصري": {
        "aliases": ["البريد المصري", "هيئه البريد", "egypt post"],
        "official_senders": {"egyptpost", "egpost"},
        "official_domains": ("egyptpost.org",),
        "domain_tokens": ("egyptpost", "eg-post"),
        "entity_type": "GOV_DELIVERY",
    },
    "إدارة المرور / خدمات حكومية": {
        "aliases": ["اداره المرور", "مخالفه مروريه", "شركه الكهرباء", "وزاره التضامن", "وزاره التموين"],
        "official_senders": {"traffic", "eg-gov", "e-finance"},
        "official_domains": ("digital.gov.eg",),
        "domain_tokens": ("traffic", "tamween", "takaful", "eg-gov", "eg-grant"),
        "entity_type": "GOV_DELIVERY",
    },
}

WORD_TOKEN_RE = re.compile(r"[\u0600-\u06FFa-zA-Z0-9_]+|[^\s\w]")
SENTENCE_SPLIT_RE = re.compile(r"[.!؟?\n]+")

# Action verbs indicating the sender is pretending to act AS the official entity (not casual friend chat)
OFFICIAL_VOICE_CUES = re.compile(
    r"(?:عميل|عزيزي|تنبيه|اشعار|تحذير|تم\s*(?:اختيار\s*رقمك|ايقاف|تعليق|تجميد|استلام|ايداع|خصم|رصد)|سيتم\s*(?:الغاء|ايقاف|تجميد)|يرجي|شحنتك|طردك|محفظتك|بطاقتك|حسابك|مخالفه\s*مروريه|قسم\s*(?:مراجعه|الامان|البطاقات)|اداره\s*الامان|فريق\s*الحمايه|الدعم\s*الفني\s*للبنك)",
    re.IGNORECASE,
)

GENERIC_BANK_ROLE_RE = re.compile(
    r"(?:قسم\s*(?:مراجعه\s*الحسابات|الامان|البطاقات|متابعه\s*العملاء)|اداره\s*الامان\s*البنكي|فريق\s*الحمايه\s*البنكيه|موظف\s*(?:الدعم\s*الفني\s*للبنك|قسم\s*البطاقات)|مراجع\s*الحسابات|خدمه\s*عملاء\s*(?:البنك|المحافظ))",
    re.IGNORECASE,
)

# Lazy singletons for Lab 1 spaCy pipelines (loaded once per process)
_NLP_EN = None
_NLP_AR = None


def get_spacy_en():
    """Load exact Lab 1 English model `spacy.load('en_core_web_sm')` once."""
    global _NLP_EN
    if _NLP_EN is None:
        _NLP_EN = spacy.load("en_core_web_sm")
    return _NLP_EN


def get_spacy_ar():
    """
    Build a real spaCy Arabic pipeline (`spacy.blank('ar')` + `entity_ruler`)
    loaded with all Egyptian Bank, E-Wallet, and Government ORG patterns.
    """
    global _NLP_AR
    if _NLP_AR is None:
        nlp_ar = spacy.blank("ar")
        ruler = nlp_ar.add_pipe("entity_ruler")
        patterns = []
        for canonical_name, meta in OFFICIAL_ENTITIES_LEXICON.items():
            ent_id = f"{canonical_name}|{meta['entity_type']}"
            for alias in meta["aliases"]:
                patterns.append({"label": "ORG", "pattern": str(alias), "id": ent_id})
        ruler.add_patterns(patterns)
        _NLP_AR = nlp_ar
    return _NLP_AR


def _safe_nltk_word_tokenize(text: str) -> List[str]:
    """Run Lab 1 `nltk.tokenize.word_tokenize` (falls back only if punkt data is missing)."""
    if not text:
        return []
    try:
        return word_tokenize(text)
    except LookupError:
        return WORD_TOKEN_RE.findall(text)


def _safe_nltk_sent_tokenize(text: str) -> List[str]:
    """Run Lab 1 `nltk.tokenize.sent_tokenize` + Arabic `؟` support."""
    if not text or not text.strip():
        return []
    try:
        sents = sent_tokenize(text.strip())
    except LookupError:
        sents = [s.strip() for s in SENTENCE_SPLIT_RE.split(text.strip()) if s.strip()]
    # Also split on Arabic question mark `؟` if present inside a sentence
    expanded = []
    for s in sents:
        parts = [p.strip() for p in re.split(r"(?<=؟)\s+", s) if p.strip()]
        expanded.extend(parts or [s])
    return expanded


def mini_nlp_inspector(text: str) -> Dict[str, Any]:
    """
    [Exact Lab 1 Final Challenge — Mini NLP Inspector]
    Runs the exact 4-part inspection pipeline from Lab_1.ipynb:
      - Part A: Text Statistics (sentences, word_tokens, unique_word_tokens,
                first_word, last_word, longest_word, avg_tokens_per_sentence)
      - Part B: NLTK Word Tokens (`word_tokenize`)
      - Part C: spaCy Named Entities (`people`, `organizations`, `locations`, `dates`,
                plus full `entities` with `spacy.explain(ent.label_)`)
      - Part D: spaCy POS Analysis (`nouns`, `verbs`, `adjectives`, `pos_tags`)
    """
    clean_text = (text or "").strip()
    sentences = _safe_nltk_sent_tokenize(clean_text)
    word_tokens = _safe_nltk_word_tokenize(clean_text)
    unique_word_tokens = set(word_tokens)

    words_simple = clean_text.split()
    first_word = words_simple[0] if words_simple else ""
    last_word = words_simple[-1] if words_simple else ""
    longest_word = max(words_simple, key=len) if words_simple else ""
    tokenized_sentences = [_safe_nltk_word_tokenize(s) for s in sentences] if sentences else []
    avg_tokens = round(
        sum(len(t) for t in tokenized_sentences) / max(1, len(tokenized_sentences)),
        2,
    ) if tokenized_sentences else 0.0

    nlp_en = get_spacy_en()
    doc = nlp_en(clean_text)

    people = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
    organizations = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
    locations = [ent.text for ent in doc.ents if ent.label_ in ("GPE", "LOC")]
    dates = [ent.text for ent in doc.ents if ent.label_ == "DATE"]

    entities = [
        {
            "text": ent.text,
            "label": ent.label_,
            "meaning": spacy.explain(ent.label_) or ent.label_,
        }
        for ent in doc.ents
    ]

    nouns = [token.text for token in doc if token.pos_ in ("NOUN", "PROPN")]
    verbs = [token.text for token in doc if token.pos_ == "VERB"]
    adjectives = [token.text for token in doc if token.pos_ == "ADJ"]
    pos_tags = [
        {"token": token.text, "pos": token.pos_, "tag": token.tag_}
        for token in doc
    ]

    return {
        "part_a_stats": {
            "char_count": len(clean_text),
            "sentence_count": len(sentences),
            "word_token_count": len(word_tokens),
            "unique_word_token_count": len(unique_word_tokens),
            "first_word": first_word,
            "last_word": last_word,
            "longest_word": longest_word,
            "avg_tokens_per_sentence": avg_tokens,
        },
        "part_b_tokens": word_tokens,
        "part_c_entities": {
            "people": people,
            "organizations": organizations,
            "locations": locations,
            "dates": dates,
            "all_entities": entities,
        },
        "part_d_pos": {
            "nouns": nouns,
            "verbs": verbs,
            "adjectives": adjectives,
            "pos_tags": pos_tags,
        },
    }


@dataclass
class InspectorNERResult:
    lab_source: str = "Lab 1 — NLTK Tokenization, Text Stats & spaCy POS/NER"
    char_count: int = 0
    word_count: int = 0
    unique_word_count: int = 0
    sentence_count: int = 0
    first_word: str = ""
    last_word: str = ""
    longest_word: str = ""
    avg_tokens_per_sentence: float = 0.0
    exclamation_count: int = 0
    punctuation_count: int = 0
    digit_ratio: float = 0.0
    lexical_entropy: float = 0.0
    tokens: List[str] = field(default_factory=list)
    sentences: List[str] = field(default_factory=list)
    pos_summary: Dict[str, List[str]] = field(default_factory=dict)
    spacy_entities: List[Dict[str, str]] = field(default_factory=list)
    entities: List[Dict[str, str]] = field(default_factory=list)
    sender_type: str = "UNKNOWN"  # PERSONAL_MOBILE | OFFICIAL_ALPHANUMERIC | UNKNOWN
    impersonation_detected: bool = False
    impersonated_entity: str = ""
    impersonation_type: str = "NONE"  # NONE | SENDER_MISMATCH | DOMAIN_BRAND_SPOOF | PERSONAL_SUPPORT_CLAIM
    reasons_ar: List[str] = field(default_factory=list)
    inspector_risk_score: float = 0.0
    numeric_features: Dict[str, float] = field(default_factory=dict)


class TextInspectorNER:
    """
    [Lab 1 Engine] Mini NLP Inspector for Arabic/Egyptian & English SMS messages.
    Uses exact Lab 1 libraries (`nltk.word_tokenize`, `nltk.sent_tokenize`,
    `spacy.load('en_core_web_sm')`, `spacy.blank('ar')` + `EntityRuler`,
    `spacy.explain`, `Counter`, `string`, `math`) for tokenization, text stats,
    POS analysis, Named Entity Recognition, and Sender-vs-Entity Impersonation!
    """

    @staticmethod
    def classify_sender(sender: str) -> str:
        s = (sender or "").strip()
        if not s:
            return "UNKNOWN"
        digits_only = re.sub(r"[\s\-()+]", "", s)
        if EGYPTIAN_PHONE_RE.fullmatch(s) or (digits_only.isdigit() and len(digits_only) >= 10):
            return "PERSONAL_MOBILE"
        if re.search(r"[a-zA-Z]", s):
            return "OFFICIAL_ALPHANUMERIC"
        return "UNKNOWN"

    def analyze(
        self,
        body: str,
        sender: str = "",
        fast_batch: bool = False,
        suspicious_urls: Optional[List[str]] = None,
    ) -> InspectorNERResult:
        """
        Run full Lab 1 NLP Inspector + Impersonation Detection.
        - `fast_batch=False` (default, used for all API calls & tests): executes full
          NLTK (`word_tokenize`, `sent_tokenize`) + spaCy `en_core_web_sm` POS/NER +
          spaCy Arabic `EntityRuler` ORG NER!
        - `fast_batch=True` (used ONLY during 83k bulk matrix extraction in `train_models.py`
          where only the 9 numeric features are needed): skips slow neural English POS/NER
          while keeping identical numeric features.
        """
        res = InspectorNERResult()
        raw = (body or "").strip()
        norm = normalize_arabic_text(raw).lower()

        # 1. Text Statistics & NLTK Tokenization (Lab 1 Tasks 1, 2 & 3)
        res.char_count = len(raw)
        if fast_batch:
            res.tokens = WORD_TOKEN_RE.findall(norm)
            sents = [s.strip() for s in SENTENCE_SPLIT_RE.split(raw) if s.strip()]
            res.sentences = sents
        else:
            res.tokens = _safe_nltk_word_tokenize(raw)
            res.sentences = _safe_nltk_sent_tokenize(raw)

        words_only = [t for t in res.tokens if re.match(r"[\u0600-\u06FFa-zA-Z0-9_]+", t)]
        res.word_count = len(words_only)
        res.unique_word_count = len(set(w.lower() for w in words_only))
        res.sentence_count = max(1, len(res.sentences)) if raw else 0
        res.first_word = words_only[0] if words_only else ""
        res.last_word = words_only[-1] if words_only else ""
        res.longest_word = max(words_only, key=len) if words_only else ""
        res.avg_tokens_per_sentence = round(len(res.tokens) / max(1, res.sentence_count), 2) if raw else 0.0
        res.exclamation_count = raw.count("!")
        res.punctuation_count = sum(1 for ch in raw if ch in string.punctuation or ch in "،؛؟")
        digit_count = sum(ch.isdigit() for ch in raw)
        res.digit_ratio = round(digit_count / max(1, res.char_count), 4)

        # Lexical entropy using Lab 1 `Counter` & `math.log2`
        if words_only:
            counts = Counter(w.lower() for w in words_only)
            total_w = len(words_only)
            res.lexical_entropy = round(
                -sum((c / total_w) * math.log2(c / total_w) for c in counts.values()),
                4,
            )

        # 2. Named Entity Recognition & POS Tagging (Lab 1 Tasks 4, 5 & Final Challenge)
        res.sender_type = self.classify_sender(sender)
        sender_norm = (sender or "").strip().lower()

        matched_orgs: List[tuple[str, Dict[str, object]]] = []
        seen_orgs = set()

        if not fast_batch:
            # 2a. Arabic/Egyptian spaCy `EntityRuler` ORG NER (`spacy.blank("ar")`)
            nlp_ar = get_spacy_ar()
            ar_doc = nlp_ar(norm)
            for ent in ar_doc.ents:
                if ent.ent_id_ and "|" in ent.ent_id_:
                    canonical_name, subtype = ent.ent_id_.split("|", 1)
                    if canonical_name not in seen_orgs:
                        seen_orgs.add(canonical_name)
                        meta = OFFICIAL_ENTITIES_LEXICON[canonical_name]
                        matched_orgs.append((canonical_name, meta))
                        res.entities.append({
                            "text": canonical_name,
                            "matched_span": ent.text,
                            "label": ent.label_,
                            "meaning": spacy.explain(ent.label_) or ent.label_,
                            "subtype": subtype,
                        })

            # 2b. English / Multilingual spaCy `en_core_web_sm` POS + NER (exact Lab 1 model!)
            nlp_en = get_spacy_en()
            en_doc = nlp_en(raw)
            res.pos_summary = {
                "nouns": [tok.text for tok in en_doc if tok.pos_ in ("NOUN", "PROPN")],
                "verbs": [tok.text for tok in en_doc if tok.pos_ == "VERB"],
                "adjectives": [tok.text for tok in en_doc if tok.pos_ == "ADJ"],
            }
            res.spacy_entities = [
                {
                    "text": ent.text,
                    "label": ent.label_,
                    "meaning": spacy.explain(ent.label_) or ent.label_,
                }
                for ent in en_doc.ents
            ]

        # Ensure substring-level Arabic alias recall while strictly skipping broad telecom
        # brand if the more specific wallet entity (e.g. "فودافون كاش") was already matched.
        for canonical_name, meta in OFFICIAL_ENTITIES_LEXICON.items():
            if canonical_name in seen_orgs:
                continue
            parent_wallet = meta.get("skip_if_present")
            if parent_wallet and parent_wallet in seen_orgs:
                continue
            for alias in meta["aliases"]:
                if alias in norm:
                    seen_orgs.add(canonical_name)
                    matched_orgs.append((canonical_name, meta))
                    res.entities.append({
                        "text": canonical_name,
                        "label": "ORG",
                        "meaning": spacy.explain("ORG") or "ORG",
                        "subtype": str(meta["entity_type"]),
                    })
                    break

        # Also clean duplicate broad telecom entity if spaCy EntityRuler matched both wallet & telecom
        if "فودافون كاش" in seen_orgs:
            res.entities = [e for e in res.entities if e["text"] != "فودافون مصر (Vodafone)"]
            matched_orgs = [(n, m) for n, m in matched_orgs if n != "فودافون مصر (Vodafone)"]
        if "أورانج كاش" in seen_orgs:
            res.entities = [e for e in res.entities if e["text"] != "أورانج مصر (Orange)"]
            matched_orgs = [(n, m) for n, m in matched_orgs if n != "أورانج مصر (Orange)"]
        if "اتصالات كاش" in seen_orgs:
            res.entities = [e for e in res.entities if e["text"] != "اتصالات مصر (e&)"]
            matched_orgs = [(n, m) for n, m in matched_orgs if n != "اتصالات مصر (e&)"]

        # 3. Sender-vs-Entity & Domain-vs-Brand Impersonation Detection
        #    Strictly distinguishes benign brand mention ("عرض فودافون في التطبيق الرسمي")
        #    from real impersonation (personal mobile OR fake/spoofed domain).
        risk = 0.0
        uses_official_voice = bool(OFFICIAL_VOICE_CUES.search(norm))
        susp_urls = suspicious_urls or []

        # 3a. Domain-vs-Brand Verification (works even when Sender is empty/UNKNOWN on web!)
        # 3a-0. Brand extracted from the suspicious URL host itself (e.g. secure-cib.xyz -> CIB)
        for u in susp_urls:
            h = re.sub(r"^https?://", "", u.strip(), flags=re.IGNORECASE).split("/", 1)[0].lower()
            for cname, cmeta in OFFICIAL_ENTITIES_LEXICON.items():
                if cname in seen_orgs:
                    continue
                if any(tok in h for tok in cmeta.get("domain_tokens", ())):
                    seen_orgs.add(cname)
                    matched_orgs.append((cname, cmeta))
                    res.entities.append({
                        "text": cname,
                        "label": "ORG",
                        "meaning": spacy.explain("ORG") or "ORG",
                        "subtype": str(cmeta["entity_type"]),
                    })

        if matched_orgs and susp_urls:
            spoof_done = False
            for org_name, meta in matched_orgs:
              if spoof_done:
                break
              official_domains = meta.get("official_domains", ())
              domain_tokens = meta.get("domain_tokens", ())
              for u in susp_urls:
                host = re.sub(r"^https?://", "", u.strip(), flags=re.IGNORECASE).split("/", 1)[0].lower()
                is_official_host = any(host == d or host.endswith("." + d) for d in official_domains)
                if not is_official_host:
                    spoofs_brand = any(tok in host for tok in domain_tokens)
                    if spoofs_brand or uses_official_voice:
                        res.impersonation_detected = True
                        res.impersonated_entity = org_name
                        res.impersonation_type = "DOMAIN_BRAND_SPOOF"
                        risk += 0.72 if spoofs_brand else 0.52
                        if spoofs_brand:
                            official_hint = official_domains[0] if official_domains else "النطاق الرسمي"
                            res.reasons_ar.append(
                                f"انتحال جهة رسمية عبر دومين مزيف: الرسالة تستخدم اسم ({org_name}) مع رابط غير رسمي ({host}) لا يتبع النطاق الرسمي ({official_hint})"
                            )
                        else:
                            res.reasons_ar.append(
                                f"انتحال جهة رسمية: الرسالة تتحدث باسم ({org_name}) وتوجه لرابط خارجي غير موثّق ({host})"
                            )
                        spoof_done = True
                        break

        # 3b. Sender-vs-Entity Verification (Personal mobile / mismatched alphanumeric sender)
        if not res.impersonation_detected:
            if matched_orgs and res.sender_type == "PERSONAL_MOBILE" and uses_official_voice:
                org_name, _ = matched_orgs[0]
                res.impersonation_detected = True
                res.impersonated_entity = org_name
                res.impersonation_type = "SENDER_MISMATCH"
                risk += 0.65
                res.reasons_ar.append(
                    f"انتحال شخصية: المُرسِل رقم موبايل شخصي ({sender}) لكنه يتحدث بصفة جهة رسمية ({org_name})"
                )
            elif matched_orgs and res.sender_type == "OFFICIAL_ALPHANUMERIC":
                org_name, meta = matched_orgs[0]
                sender_ok = any(sender_norm in m2["official_senders"] for _, m2 in matched_orgs)
                if not sender_ok and uses_official_voice:
                    res.impersonation_detected = True
                    res.impersonated_entity = org_name
                    res.impersonation_type = "SENDER_MISMATCH"
                    risk += 0.45
                    res.reasons_ar.append(
                        f"اسم المُرسِل ({sender}) لا يطابق الاسم الرسمي للجهة المذكورة ({org_name})"
                    )
            elif res.sender_type == "PERSONAL_MOBILE" and GENERIC_BANK_ROLE_RE.search(norm):
                res.impersonation_detected = True
                res.impersonated_entity = "جهة بنكية / دعم فني"
                res.impersonation_type = "PERSONAL_SUPPORT_CLAIM"
                risk += 0.68
                res.reasons_ar.append(
                    f"انتحال صفة دعم بنكي: المُرسِل رقم موبايل شخصي ({sender}) يدّعي أنه من قسم مراجعة الحسابات أو الأمان البنكي"
                )

        if res.exclamation_count >= 2:
            risk += 0.12

        res.inspector_risk_score = round(min(1.0, max(0.0, risk)), 4)

        # Numeric feature vector fed into Lab 3 classifier (keys kept 100% backward-compatible!)
        res.numeric_features = {
            "char_count": float(res.char_count),
            "word_count": float(res.word_count),
            "exclamation_count": float(res.exclamation_count),
            "digit_ratio": float(res.digit_ratio),
            "sender_is_personal": float(res.sender_type == "PERSONAL_MOBILE"),
            "sender_is_official": float(res.sender_type == "OFFICIAL_ALPHANUMERIC"),
            "mentioned_official_org": float(len(matched_orgs) > 0),
            "impersonation_detected": float(res.impersonation_detected),
            "inspector_risk_score": float(res.inspector_risk_score),
        }
        return res
