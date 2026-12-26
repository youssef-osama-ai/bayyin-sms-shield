"""
SMS Shield (Bayyin) NLP Engine — Aligned 1:1 with AIE241 Labs 1–4.
"""

from .lab1_inspector_ner import TextInspectorNER, mini_nlp_inspector
from .lab2_regex_shield import (
    RegexShield,
    convert_dates_to_iso,
    extract_structured_info,
    is_valid_course_code,
    normalize_arabic_text,
    regex_sent_split,
    regex_tokenize,
    show,
)
from .lab3_tfidf_classifier import (
    TfidfNGramClassifier,
    bow_manual,
    co_matrix,
    compute_sparsity,
    manual_tfidf,
    one_hot as lab3_one_hot,
    student_one_hot,
)
from .lab4_word2vec_sgns import (
    Word2VecSGNSEngine,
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
from .fusion_engine import SMSShieldAnalyzer

__all__ = [
    "TextInspectorNER",
    "mini_nlp_inspector",
    "RegexShield",
    "normalize_arabic_text",
    "show",
    "regex_tokenize",
    "regex_sent_split",
    "is_valid_course_code",
    "convert_dates_to_iso",
    "extract_structured_info",
    "TfidfNGramClassifier",
    "lab3_one_hot",
    "student_one_hot",
    "bow_manual",
    "compute_sparsity",
    "manual_tfidf",
    "co_matrix",
    "Word2VecSGNSEngine",
    "lab4_one_hot",
    "bag_of_words",
    "context_words",
    "new_vectors",
    "softmax",
    "train_full_softmax",
    "sigmoid",
    "sgns_loss",
    "sgns_step",
    "train_sgns",
    "SMSShieldAnalyzer",
]
