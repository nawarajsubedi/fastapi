import re

from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer, RecognizerResult
from presidio_analyzer.predefined_recognizers import (
    AbaRoutingRecognizer,
    AuTfnRecognizer,
    CaSinRecognizer,
    InAadhaarRecognizer,
    InPanRecognizer,
    InPassportRecognizer,
    SgFinRecognizer,
    UkNinoRecognizer,
    UkPassportRecognizer,
)
from presidio_anonymizer import AnonymizerEngine

# Detections below this confidence are dropped. Weak patterns (e.g. bank account
# numbers, 0.05) only pass when a context word like "account" is nearby.
SCORE_THRESHOLD = 0.4

# Presidio ships these but doesn't load them by default. Add or remove classes
# here to choose which countries' national IDs are detected.
EXTRA_RECOGNIZERS = [
    AbaRoutingRecognizer,
    AuTfnRecognizer,
    CaSinRecognizer,
    InAadhaarRecognizer,
    InPanRecognizer,
    InPassportRecognizer,
    SgFinRecognizer,
    UkNinoRecognizer,
    UkPassportRecognizer,
]

# SWIFT/BIC has no built-in recognizer. The pattern also matches ordinary
# all-caps words, so its base score is below the threshold and it only counts
# when "swift" or "bic" appears nearby. Presidio ignores case by default, which
# would also match lowercase words, so the flags here leave out IGNORECASE.
SWIFT_RECOGNIZER = PatternRecognizer(
    supported_entity="SWIFT_CODE",
    patterns=[Pattern("swift_bic", r"\b[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}(?:[A-Z0-9]{3})?\b", 0.1)],
    context=["swift", "bic"],
    global_regex_flags=re.MULTILINE | re.DOTALL,
)


def build_analyzer() -> AnalyzerEngine:
    # Default NLP engine: spaCy en_core_web_lg for names, places and dates.
    analyzer = AnalyzerEngine()
    for recognizer in EXTRA_RECOGNIZERS:
        analyzer.registry.add_recognizer(recognizer())
    analyzer.registry.add_recognizer(SWIFT_RECOGNIZER)
    return analyzer


def _is_real_date(text: str) -> bool:
    # spaCy tags bare digit runs (account numbers, years) and words like
    # "yesterday" as DATE. Keep only dates with both digits and other characters,
    # e.g. "14 March 1985" or "1985-03-14".
    has_digit = any(c.isdigit() for c in text)
    has_other = any(not c.isdigit() and not c.isspace() for c in text)
    return has_digit and has_other


def _drop_overlaps(results: list[RecognizerResult]) -> list[RecognizerResult]:
    # When detections overlap, keep the longest span (so nothing is left
    # unmasked), then the highest score.
    kept: list[RecognizerResult] = []
    for r in sorted(results, key=lambda r: (-(r.end - r.start), -r.score)):
        if all(r.end <= k.start or r.start >= k.end for k in kept):
            kept.append(r)
    return sorted(kept, key=lambda r: r.start)


def deidentify(
    analyzer: AnalyzerEngine, anonymizer: AnonymizerEngine, text: str
) -> tuple[str, list[RecognizerResult]]:
    results = analyzer.analyze(text=text, language="en", score_threshold=SCORE_THRESHOLD)
    results = [
        r for r in results
        if r.entity_type != "DATE_TIME" or _is_real_date(text[r.start:r.end])
    ]
    results = _drop_overlaps(results)
    # Default operator replaces each value with its type, e.g. "<EMAIL_ADDRESS>".
    anonymized = anonymizer.anonymize(text=text, analyzer_results=results)
    return anonymized.text, results
