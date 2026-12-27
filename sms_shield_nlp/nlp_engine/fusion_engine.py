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
        if "WALLET" in entity_types and "fake_prize_trigger" not in regex_rules:
            return "wallet_fraud", CATEGORY_LABELS_AR["wallet_fraud"]
        if "BANK" in entity_types and ("urgency_threat" in regex_rules or "sensitive_data_request" in regex_rules or "attached_form_phishing" in regex_rules):
            return "bank_impersonation", CATEGORY_LABELS_AR["bank_impersonation"]
        if "GOV_DELIVERY" in entity_types and suspicious_urls:
            return "phishing_delivery", CATEGORY_LABELS_AR["phishing_delivery"]
        return w2v_cat_key, CATEGORY_LABELS_AR.get(w2v_cat_key, "احتيال ونصب عام")

    def analyze(self, body: str, sender: str = "") -> Dict[str, Any]:
        # 1. [Lab 2] Regex Shield & Information Extraction (`re`, `Counter`, `show`)
        l2 = self.regex_shield.analyze(body=body, sender=sender)

        # 2. [Lab 1] NLTK Tokenization, Text Stats & spaCy POS/NER + Domain-vs-Brand Verification
        l1 = self.inspector_ner.analyze(
            body=body,
            sender=sender,
            suspicious_urls=l2.suspicious_urls,
        )

        # Combine numeric signals from Lab 1 & Lab 2 for Lab 3
        combined_num = {**l2.numeric_features, **l1.numeric_features}

        # 3. [Lab 3] CountVectorizer + Dual Word/Char TF-IDF + Cosine Similarity
        l3 = self.tfidf_model.analyze(body, combined_num)

        # 4. [Lab 4] Word2Vec SGNS Semantic Embeddings Classifier
        l4 = self.w2v_model.analyze(body)

        # ------------------------------------------------------------------
        # Risk Fusion Formula (Exact 100%-Sum Weighted Ensemble + Explicit Audit)
        #   Weights ALWAYS sum to exactly 100%:
        #     Lab 1 (NER)      = 15%
        #     Lab 2 (Regex)    = 25%
        #     Lab 3 (TF-IDF)   = 40%
        #     Lab 4 (Word2Vec) = 20%
        # ------------------------------------------------------------------
        p_tfidf = float(l3["tfidf_scam_prob"])
        p_embed = float(l4["embedding_scam_prob"])
        p_regex = float(l2.regex_risk_score)
        p_insp = float(l1.inspector_risk_score)

        W1, W2, W3, W4 = 0.15, 0.25, 0.40, 0.20
        c_l1 = W1 * p_insp
        c_l2 = W2 * p_regex
        c_l3 = W3 * p_tfidf
        c_l4 = W4 * p_embed
        base_fused = c_l1 + c_l2 + c_l3 + c_l4
        base_score = int(round(min(0.99, max(0.0, base_fused)) * 100))

        fused_prob = base_fused
        override_reason_ar = None

        # Explicit, auditable Decision Rules (EVERY adjustment is reported transparently!)
        if l2.is_security_advisory and not l1.impersonation_detected and not l2.suspicious_urls and len(l2.matched_rules) == 0:
            if fused_prob > 0.12:
                fused_prob = min(fused_prob, 0.08)
                override_reason_ar = "تعديل النية والسياق (Negation/Intent): رُصد نفي صريح وتحذير توعوي بعدم مشاركة البيانات دون أي روابط أو طلب بيانات."
        elif (
            l2.is_legit_otp_pattern
            and l1.sender_type == "OFFICIAL_ALPHANUMERIC"
            and not l1.impersonation_detected
            and not l2.suspicious_urls
            and len(l2.matched_rules) == 0
        ):
            if fused_prob > 0.08:
                fused_prob = min(fused_prob, 0.08)
                override_reason_ar = "قاعدة حماية الـ OTP: كود تحقق رسمي بدون روابط مشبوهة أو طلب مشاركة."
        else:
            if "otp_theft_request" in l2.matched_rules and fused_prob < 0.94:
                fused_prob = 0.94
                override_reason_ar = "قاعدة حماية حرجة (Override): طلب إرسال أو مشاركة كود OTP السري يرفع الخطورة تلقائياً إلى 94% كحد أدنى."
            elif l1.impersonation_detected and (l2.suspicious_urls or "sensitive_data_request" in l2.matched_rules) and fused_prob < 0.92:
                fused_prob = 0.92
                override_reason_ar = "قاعدة حماية حرجة (Override): ثبوت انتحال جهة رسمية مع رابط مشبوه أو طلب بيانات يرفع الخطورة إلى 92% كحد أدنى."
            elif ("impersonation_emergency_transfer" in l2.matched_rules or "wallet_mistake_scam" in l2.matched_rules) and fused_prob < 0.80:
                fused_prob = 0.80
                override_reason_ar = "قاعدة حماية (Override): طلب تحويل أموال عاجل عبر انتحال شخص قريب أو حيلة التحويل بالخطأ يرفع الخطورة إلى 80% كحد أدنى."
            elif len(l2.matched_rules) >= 2 and fused_prob < 0.88:
                fused_prob = 0.88
                override_reason_ar = "قاعدة حماية (Override): تطابق مؤشرين أو أكثر من قواعد النصب الصريحة يرفع الخطورة إلى 88% كحد أدنى."
            elif l2.advisory_hijack_detected and "attached_form_phishing" in l2.matched_rules and fused_prob < 0.64:
                fused_prob = 0.64
                override_reason_ar = "تحليل السياق والنية (Stage 5 — Advisory Hijack): تبدأ الرسالة بتحذير أمني ظاهري، لكنها تنتهي بطلب مراجعة بيانات عبر نموذج تحقق مرفق غير محدد المصدر."
            elif "attached_form_phishing" in l2.matched_rules and fused_prob < 0.56:
                fused_prob = 0.56
                override_reason_ar = "تحليل السياق والنية (Stage 5 — Calm Phishing CTA): رُصد طلب مراجعة أو تحديث بيانات الحساب عبر صفحة/نموذج تحقق مرفق غير موثّق — يُصنّف كمشتبه به لحين التحقق من المصدر."
            elif p_tfidf >= 0.90 and p_embed >= 0.88 and not l2.is_security_advisory and not l2.negation_detected and fused_prob < 0.78:
                fused_prob = 0.78
                override_reason_ar = "قاعدة إجماع التعلم الآلي (ML Consensus): توافق قوي جداً بين TF-IDF (≥90%) و Word2Vec (≥88%) على أن النص احتيالي."
            elif p_embed >= 0.72 and (l1.impersonation_detected or len(l2.matched_rules) >= 1) and fused_prob < 0.78:
                fused_prob = 0.78
                override_reason_ar = "قاعدة تعزيز دلالي: تطابق التحليل الدلالي (Lab 4) مع مؤشرات القواعد أو الانتحال."
            elif p_insp == 0.0 and p_regex == 0.0 and len(l2.suspicious_urls) == 0 and p_tfidf < 0.20 and fused_prob > 0.15:
                fused_prob = min(fused_prob, 0.12)
                override_reason_ar = "حماية ضد الإنذار الكاذب: إجماع طبقات NER و Regex و TF-IDF على سلامة النص يمنع طبقة واحدة من رفع الخطورة."

        risk_score = int(round(min(0.99, max(0.0, fused_prob)) * 100))
        override_delta = risk_score - base_score

        # Risk level & cross-lab consensus / confidence score
        if risk_score >= 85:
            risk_level_ar = "خطورة مرتفعة جداً"
        elif risk_score >= 75:
            risk_level_ar = "خطورة مرتفعة"
        elif risk_score >= 40:
            risk_level_ar = "خطورة متوسطة"
        else:
            risk_level_ar = "خطورة منخفضة"

        active_scores = [p_tfidf, p_embed, p_regex]
        if l1.entities or l1.impersonation_detected:
            active_scores.append(p_insp)
        spread = max(active_scores) - min(active_scores)
        decision_margin = abs(fused_prob - 0.50) * 2.0
        confidence_score = int(round(min(0.98, max(0.52, 0.55 + 0.35 * decision_margin + 0.12 * (1.0 - spread))) * 100))

        disagreement_note_ar = None
        if risk_score < 40 and p_embed >= 0.65 and p_tfidf < 0.25 and p_regex < 0.15:
            disagreement_note_ar = (
                f"ملاحظة شفافية: الطبقة الدلالية (Lab 4 = {round(p_embed * 100)}%) أشارت لتشابه جزئي في المفردات، "
                "بينما أكدت طبقات الكيانات والقواعد و TF-IDF خلو الرسالة من أي رابط أو طلب بيانات — فتم ترجيح إجماع الطبقات."
            )
        elif risk_score >= 75 and p_insp == 0.0 and len(l1.entities) > 0 and l1.sender_type == "UNKNOWN":
            disagreement_note_ar = (
                "ملاحظة شفافية: ذُكرت جهة رسمية داخل النص دون توفر هوية مُرسِل للتحقق، "
                "بينما أثبتت بقية الطبقات (القواعد والتحليل اللغوي والدلالي) وجود مؤشرات احتيال قوية."
            )
        elif spread >= 0.65 and risk_score >= 40 and risk_score < 75:
            disagreement_note_ar = (
                "ملاحظة شفافية: يوجد تباين بين نتائج الطبقات الأربعة؛ يُنصح بمراجعة هوية المُرسِل وعدم الضغط على أي روابط."
            )

        # Exact mathematically transparent layer weights (sum = 100%) + exact risk points
        layer_impacts = {
            "lab_1_ner": {"score_pct": round(p_insp * 100, 1), "weight_pct": 15, "risk_points": round(c_l1 * 100, 1)},
            "lab_2_regex": {"score_pct": round(p_regex * 100, 1), "weight_pct": 25, "risk_points": round(c_l2 * 100, 1)},
            "lab_3_tfidf": {"score_pct": round(p_tfidf * 100, 1), "weight_pct": 40, "risk_points": round(c_l3 * 100, 1)},
            "lab_4_w2v": {"score_pct": round(p_embed * 100, 1), "weight_pct": 20, "risk_points": round(c_l4 * 100, 1)},
        }
        decision_math = {
            "weights_sum_pct": 100,
            "base_weighted_score": base_score,
            "override_delta": override_delta,
            "final_risk_score": risk_score,
            "override_reason_ar": override_reason_ar,
            "detected_intent": (
                "ADVISORY_HIJACK" if l2.advisory_hijack_detected
                else "CALM_PHISHING_CTA" if "attached_form_phishing" in l2.matched_rules
                else "OTP_VERIFICATION" if l2.is_legit_otp_pattern
                else "SECURITY_ADVISORY" if l2.is_security_advisory
                else "SCAM_REQUEST" if risk_score >= 40
                else "NORMAL_INFO"
            ),
            "negation_detected": l2.negation_detected,
            "quoted_scam_detected": l2.quoted_scam_detected,
            "advisory_hijack_detected": l2.advisory_hijack_detected,
        }
        layer_contributions = {
            "lab_1_ner_pct": round(c_l1 * 100, 1),
            "lab_2_regex_pct": round(c_l2 * 100, 1),
            "lab_3_tfidf_pct": round(c_l3 * 100, 1),
            "lab_4_w2v_pct": round(c_l4 * 100, 1),
        }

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
            if l2.is_security_advisory:
                action_recommendation = "رسالة توعوية/تحذير أمني سليم يحذّرك من مشاركة البيانات ولا يطلب منك إرسال أي معلومات أو الضغط على روابط."
            elif l1.sender_type == "UNKNOWN" and l1.entities:
                action_recommendation = "محتوى الرسالة لا يحتوي على مؤشرات احتيال واضحة (ملاحظة: لم يتم إدخال هوية المُرسِل للتحقق من صدورها رسمياً عن الجهة المذكورة)."
            else:
                action_recommendation = "محتوى الرسالة لا يحتوي على مؤشرات احتيال واضحة."
            disable_links = False

        # Aggregate Arabic human-readable reasons
        reasons: List[str] = []
        if status in ("SCAM", "SUSPICIOUS"):
            reasons.extend(l1.reasons_ar)
            reasons.extend(l2.reasons_ar)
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
        elif l2.is_security_advisory:
            cat_key, cat_ar = "safe_security_advisory", "تنبيه أمني وتوعية (آمن)"
        else:
            cat_key, cat_ar = "safe_message", "رسالة آمنة"

        return {
            "status": status,
            "ui_badge_color": ui_color,
            "risk_score": risk_score,
            "risk_level_ar": risk_level_ar,
            "confidence_score": confidence_score,
            "decision_math": decision_math,
            "layer_impacts": layer_impacts,
            "layer_contributions": layer_contributions,
            "disagreement_note_ar": disagreement_note_ar,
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
                "url_analysis": l2.url_analysis,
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
                    "impersonation_type": l1.impersonation_type,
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
