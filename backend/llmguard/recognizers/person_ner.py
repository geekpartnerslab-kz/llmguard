"""NER-based распознаватель ФИО через spaCy."""

from __future__ import annotations

from typing import List, Optional

from presidio_analyzer import (
    AnalysisExplanation,
    EntityRecognizer,
    RecognizerResult,
)
from presidio_analyzer.nlp_engine import NlpArtifacts


class PersonNerRecognizer(EntityRecognizer):
    """Распознаватель ФИО на основе spaCy NER (PER entity).

    Использует модель ru_core_news_sm для русского языка
    и en_core_web_lg для английского.
    """

    ENTITIES = ["PERSON"]

    DEFAULT_EXPLANATION = "Identified as person name by spaCy NER model"

    # Контекстные слова повышают score
    CONTEXT_WORDS = [
        "клиент", "заявитель", "гражданин", "пользователь",
        "фио", "имя", "фамилия", "отчество",
        "контактное лицо", "представитель", "директор",
        "mr", "mrs", "ms", "dr",
    ]

    def __init__(
        self,
        supported_language: str = "ru",
        supported_entities: Optional[List[str]] = None,
    ):
        super().__init__(
            supported_entities=supported_entities or self.ENTITIES,
            supported_language=supported_language,
            name="PersonNerRecognizer",
        )

    def load(self) -> None:
        """No-op — model is loaded via the NLP engine."""
        pass

    def analyze(
        self,
        text: str,
        entities: List[str],
        nlp_artifacts: Optional[NlpArtifacts] = None,
    ) -> List[RecognizerResult]:
        results = []

        if nlp_artifacts is None:
            return results

        for ent in nlp_artifacts.entities:
            # spaCy Russian model uses PER for person names
            if ent.label_ in ("PER", "PERSON"):
                # Base score
                score = 0.75

                # Boost score if context words are nearby
                text_lower = text.lower()
                ent_start = max(0, ent.start_char - 100)
                context = text_lower[ent_start:ent.start_char]
                for word in self.CONTEXT_WORDS:
                    if word in context:
                        score = min(score + 0.15, 1.0)
                        break

                # Boost if the entity looks like a real name (capitalized words)
                name_text = text[ent.start_char:ent.end_char]
                words = name_text.split()
                if all(w[0].isupper() for w in words if w):
                    score = min(score + 0.1, 1.0)

                explanation = AnalysisExplanation(
                    recognizer=self.__class__.__name__,
                    original_score=score,
                    textual_explanation=self.DEFAULT_EXPLANATION,
                )

                results.append(
                    RecognizerResult(
                        entity_type="PERSON",
                        start=ent.start_char,
                        end=ent.end_char,
                        score=score,
                        analysis_explanation=explanation,
                        recognition_metadata={
                            RecognizerResult.RECOGNIZER_NAME_KEY: self.name,
                        },
                    )
                )

        return results
