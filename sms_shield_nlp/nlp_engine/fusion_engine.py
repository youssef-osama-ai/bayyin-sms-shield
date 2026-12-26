"""
==============================================================================
MODULE 5: 4-LAB HYBRID FUSION ENGINE (MASTER ANALYZER)
==============================================================================
Combines all 4 course labs into one explainable, mobile-ready SMS decision:
  - [Lab 2] RegexShield          -> `re` + `Counter` + `show()`, cleaning, extraction, OTP
  - [Lab 1] TextInspectorNER     -> NLTK tokenization, spaCy POS/NER, impersonation check
  - [Lab 3] TfidfNGramClassifier -> `CountVectorizer`, Dual Word/Char `TfidfVectorizer`,
                                    `cosine_similarity`, `manual_tfidf`, `co_matrix`
  - [Lab 4] Word2VecSGNSEngine   -> Pure-NumPy Word2Vec SGNS (`context_words`, `sigmoid`,
                                    `sgns_loss`, `softmax`) + 5-class semantic category

Final UI Statuses (for Mobile Visual Identity):
  - SAFE        (Green)  : Normal personal or official message
  - OTP         (Blue)   : Verified one-time passcode card with quick-copy
  - SUSPICIOUS  (Amber)  : Risk 40–74% — Warning banner
  - SCAM        (Red)    : Risk 75–100% — Danger alert, links locked, spans highlighted
==============================================================================
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List
import joblib

from .lab1_inspector_ner import TextInspectorNER
from .lab2_regex_shield import RegexShield
from .lab3_tfidf_classifier import TfidfNGramClassifier
from .lab4_word2vec_sgns import CATEGORY_LABELS_AR, Word2VecSGNSEngine


class SMSShieldAnalyzer:
    """
    Production inference engine orchestrating Lab 1 + Lab 2 + Lab 3 + Lab 4.
    """

    def __init__(
        self,
        tfidf_model: TfidfNGramClassifier,
        w2v_model: Word2VecSGNSEngine,
    ):
        self.regex_shield = RegexShield()
        self.inspector_ner = TextInspectorNER()
        self.tfidf_model = tfidf_model
        self.w2v_model = w2v_model

    @classmethod
    def load(cls, artifacts_dir: Path) -> "SMSShieldAnalyzer":
        tfidf_model = joblib.load(artifacts_dir / "lab3_tfidf_model.joblib")
        w2v_model = joblib.load(artifacts_dir / "lab4_w2v_sgns_model.joblib")
        return cls(tfidf_model=tfidf_model, w2v_model=w2v_model)

    def save(self, artifacts_dir: Path) -> None:
        artifacts_dir.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.tfidf_model, artifacts_dir / "lab3_tfidf_model.joblib")
        joblib.dump(self.w2v_model, artifacts_dir / "lab4_w2v_sgns_model.joblib")

    def _refine_category(
        self,
        w2v_cat_key: str,
        regex_rules: List[str],
        entities: List[Dict[str, str]],
        suspicious_urls: List[str],
    ) -> tuple[str, str]:
        """Align predicted category with explicit Lab 1/2 evidence when unmistakable."""
        if "wallet_mistake_scam" in regex_rules:
            return "wallet_fraud", CATEGORY_LABELS_AR["wallet_fraud"]
        if "fake_prize_trigger" in regex_rules:
            return "fake_prize", CATEGORY_LABELS_AR["fake_prize"]
        if "fake_job_easy_money" in regex_rules:
            return "fake_job_investment", CATEGORY_LABELS_AR["fake_job_investment"]
        entity_types = {e["subtype"] for e in entities if "subtype" in e}
        if "BANK" in entity_types and ("urgency_threat" in regex_rules or "sensitive_data_request" in regex_rules):
            return "bank_impersonation", CATEGORY_LABELS_AR["bank_impersonation"]
        if "GOV_DELIVERY" in entity_types and suspicious_urls:
            return "phishing_delivery", CATEGORY_LABELS_AR["phishing_delivery"]
        return w2v_cat_key, CATEGORY_LABELS_AR.get(w2v_cat_key, "احتيال ونصب عام")

    def analyze(self, body: str, sender: str = "") -> Dict[str, Any]:
        # 1. [Lab 2] Regex Shield & Information Extraction (`re`, `Counter`, `show`)
        l2 = self.regex_shield.analyze(body=body, sender=sender)

        # 2. [Lab 1] NLTK Tokenization, Text Stats & spaCy POS/NER Impersonation Check
        l1 = self.inspector_ner.analyze(body=body, sender=sender)

        # Combine numeric signals from Lab 1 & Lab 2 for Lab 3
        combined_num = {**l2.numeric_features, **l1.numeric_features}

        # 3. [Lab 3] CountVectorizer + Dual Word/Char TF-IDF + Cosine Similarity
        l3 = self.tfidf_model.analyze(body, combined_num)

        # 4. [Lab 4] Word2Vec SGNS Semantic Embeddings Classifier
        l4 = self.w2v_model.analyze(body)

        # ------------------------------------------------------------------
        # Risk Fusion Formula (Weighted Ensemble of all 4 Labs)
        # ------------------------------------------------------------------
        p_tfidf = float(l3["tfidf_scam_prob"])
        p_embed = float(l4["embedding_scam_prob"])
        p_regex = float(l2.regex_risk_score)
        p_insp = float(l1.inspector_risk_score)

        # Base weighted ensemble score (ML + Regex) + Lab 1 Impersonation additive booster
        fused_prob = (
            0.48 * p_tfidf
            + 0.30 * p_embed
            + 0.22 * p_regex
            + 0.20 * p_insp
        )

        # High-precision safety overrides:
        if l1.impersonation_detected and (l2.suspicious_urls or "sensitive_data_request" in l2.matched_rules):
            fused_prob = max(fused_prob, 0.92)
        if len(l2.matched_rules) >= 2:
            fused_prob = max(fused_prob, 0.86)
        if p_embed >= 0.95 and p_tfidf >= 0.50 and (l2.suspicious_urls or l2.phones_in_body or l2.amounts):
            fused_prob = max(fused_prob, 0.80)
        if (
            l2.is_legit_otp_pattern
            and l1.sender_type == "OFFICIAL_ALPHANUMERIC"
            and not l1.impersonation_detected
            and not l2.suspicious_urls
            and len(l2.matched_rules) == 0
        ):
            fused_prob = min(fused_prob, 0.10)

        risk_score = int(round(min(1.0, max(0.0, fused_prob)) * 100))

        # Map Risk Score -> 4 Mobile Visual Identity States
        if risk_score >= 75:
            status = "SCAM"
            ui_color = "RED"
            action_recommendation = "احذر! لا تضغط على أي رابط ولا تشارك أي بيانات. يُنصح بحظر المُرسِل فوراً."
            disable_links = True
        elif risk_score >= 40:
            status = "SUSPICIOUS"
            ui_color = "AMBER"
            action_recommendation = "انتبه: الرسالة تحتوي على مؤشرات مشبوهة. تأكد من هوية المُرسِل قبل التفاعل."
            disable_links = True
        elif l2.is_legit_otp_pattern and l2.otp_code:
            status = "OTP"
            ui_color = "BLUE"
            action_recommendation = f"كود تفعيل آمن ({l2.otp_code}) — لا تشاركه مع أي شخص."
            disable_links = False
        else:
            status = "SAFE"
            ui_color = "GREEN"
            action_recommendation = "رسالة آمنة لا تحتوي على مؤشرات نصب."
            disable_links = False

        # Aggregate Arabic human-readable reasons
        reasons: List[str] = []
        reasons.extend(l1.reasons_ar)
        reasons.extend(l2.reasons_ar)
        if status in ("SCAM", "SUSPICIOUS"):
            if p_tfidf >= 0.70 and l3["top_suspicious_ngrams"]:
                top_words = "، ".join(l3["top_suspicious_ngrams"][:3])
                reasons.append(f"تحليل العبارات (TF-IDF N-Grams) رصد أنماط احتيال قوية مثل: ({top_words})")
            if p_embed >= 0.70:
                reasons.append("التحليل الدلالي (Word2Vec Embeddings) يطابق أسلوب ومعاني رسائل النصب المصرية")

        seen_r = set()
        unique_reasons = []
        for r in reasons:
            if r not in seen_r:
                seen_r.add(r)
                unique_reasons.append(r)

        if status in ("SCAM", "SUSPICIOUS"):
            cat_key, cat_ar = self._refine_category(
                str(l4["predicted_category_key"]),
                l2.matched_rules,
                l1.entities,
                l2.suspicious_urls,
            )
        elif status == "OTP":
            cat_key, cat_ar = "safe_otp", "كود تفعيل / رمز تحقق (OTP)"
        else:
            cat_key, cat_ar = "safe_message", "رسالة آمنة"

        return {
            "status": status,
            "ui_badge_color": ui_color,
            "risk_score": risk_score,
            "is_scam": status == "SCAM",
            "disable_links": disable_links,
            "category_key": cat_key,
            "category_ar": cat_ar,
            "recommendation_ar": action_recommendation,
            "reasons_ar": unique_reasons,
            "highlighted_spans": l2.highlighted_spans if status in ("SCAM", "SUSPICIOUS") else [],
            "extracted": {
                "urls": l2.urls,
                "suspicious_urls": l2.suspicious_urls,
                "phones": l2.phones_in_body,
                "amounts": l2.amounts,
                "otp_code": l2.otp_code if status == "OTP" else None,
                "entities": l1.entities,
                "sender_type": l1.sender_type,
                "structured_info": l2.structured_info,
            },
            "labs_breakdown": {
                "lab_1_inspector_ner": {
                    "source": l1.lab_source,
                    "risk_score": round(l1.inspector_risk_score * 100, 1),
                    "word_count": l1.word_count,
                    "unique_word_count": l1.unique_word_count,
                    "sentence_count": l1.sentence_count,
                    "longest_word": l1.longest_word,
                    "impersonation_detected": l1.impersonation_detected,
                    "impersonated_entity": l1.impersonated_entity or None,
                    "entities": l1.entities,
                    "spacy_entities": l1.spacy_entities,
                    "pos_summary": l1.pos_summary,
                },
                "lab_2_regex_shield": {
                    "source": l2.lab_source,
                    "risk_score": round(l2.regex_risk_score * 100, 1),
                    "matched_rules": l2.matched_rules,
                    "normalized_text": l2.normalized_text,
                    "highlighted_text_show": l2.highlighted_text,
                    "top_words": l2.top_words,
                },
                "lab_3_tfidf_ngrams": {
                    "source": l3["lab_source"],
                    "scam_probability": round(p_tfidf * 100, 1),
                    "text_only_probability": round(float(l3["tfidf_text_only_prob"]) * 100, 1),
                    "scam_centroid_cosine": l3["scam_centroid_cosine"],
                    "safe_centroid_cosine": l3["safe_centroid_cosine"],
                    "bow_sparsity": l3["bow_sparsity"],
                    "top_suspicious_ngrams": l3["top_suspicious_ngrams"],
                },
                "lab_4_word2vec_sgns": {
                    "source": l4["lab_source"],
                    "scam_probability": round(p_embed * 100, 1),
                    "semantic_category_ar": l4["predicted_category_ar"],
                    "cosine_similarity": l4["category_cosine_similarity"],
                    "context_window_sample": l4["context_window_sample"],
                    "sgns_final_epoch_loss": l4["sgns_final_epoch_loss"],
                },
            },
        }
