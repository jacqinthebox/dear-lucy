"""Shared, reversible anonymizer used by the chat app and the proxy.

One Anonymizer instance keeps one mapping for its whole lifetime, so the
same value always gets the same placeholder across calls.
"""

import os
import re
from pathlib import Path

from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

PLACEHOLDER_RE = re.compile(r"<[A-Z_]+_\d+>")
GUID_RE = r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b"


def _read_list(path: str | None) -> list[str]:
    """One term per line, '#' starts a comment."""
    if not path or not Path(path).exists():
        return []
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.startswith("#")]


class Anonymizer:
    def __init__(self) -> None:
        self.language = os.getenv("ANON_LANGUAGE", "en")
        model = os.getenv("ANON_SPACY_MODEL", "en_core_web_lg")
        nlp = NlpEngineProvider(
            nlp_configuration={
                "nlp_engine_name": "spacy",
                "models": [{"lang_code": self.language, "model_name": model}],
            }
        ).create_engine()
        self.analyzer = AnalyzerEngine(
            nlp_engine=nlp, supported_languages=[self.language]
        )

        # Azure subscription and tenant IDs, and other GUIDs.
        self.analyzer.registry.add_recognizer(
            PatternRecognizer(
                supported_entity="GUID",
                supported_language=self.language,
                patterns=[Pattern("guid", GUID_RE, 0.9)],
            )
        )
        # Terms that must always be replaced, e.g. customer and project names.
        deny = _read_list(os.getenv("ANON_DENYLIST", "denylist.txt"))
        if deny:
            self.analyzer.registry.add_recognizer(
                PatternRecognizer(
                    supported_entity="CUSTOM",
                    supported_language=self.language,
                    deny_list=deny,
                )
            )
        # Never replace our own placeholders or allowlisted terms.
        allow = _read_list(os.getenv("ANON_ALLOWLIST", "allowlist.txt"))
        self.allow_list = [PLACEHOLDER_RE.pattern] + [re.escape(t) for t in allow]

        self.engine = AnonymizerEngine()
        self.to_placeholder: dict[str, str] = {}
        self.to_original: dict[str, str] = {}
        self.counters: dict[str, int] = {}

    def _placeholder(self, entity_type: str, original: str) -> str:
        if original not in self.to_placeholder:
            self.counters[entity_type] = self.counters.get(entity_type, 0) + 1
            ph = f"<{entity_type}_{self.counters[entity_type]}>"
            self.to_placeholder[original] = ph
            self.to_original[ph] = original
        return self.to_placeholder[original]

    def anonymize(self, text: str) -> tuple[str, list[list[str]]]:
        """Return anonymized text and rows of [placeholder, type, original]."""
        results = self.analyzer.analyze(
            text=text,
            language=self.language,
            allow_list=self.allow_list,
            allow_list_match="regex",
        )
        rows: dict[str, list[str]] = {}

        def make(entity_type: str):
            def replace(original: str) -> str:
                ph = self._placeholder(entity_type, original)
                rows[ph] = [ph, entity_type, original]
                return ph

            return replace

        operators = {
            r.entity_type: OperatorConfig("custom", {"lambda": make(r.entity_type)})
            for r in results
        }
        out = self.engine.anonymize(
            text=text, analyzer_results=results, operators=operators
        )
        return out.text, list(rows.values())

    def deanonymize(self, text: str) -> tuple[str, list[str]]:
        """Put originals back. Also return placeholders we do not know."""
        unknown: list[str] = []

        def swap(m: re.Match) -> str:
            ph = m.group(0)
            if ph in self.to_original:
                return self.to_original[ph]
            unknown.append(ph)
            return ph

        return PLACEHOLDER_RE.sub(swap, text), unknown
