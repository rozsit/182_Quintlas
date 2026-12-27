"""The lower part of the game: question, three cards, feedback and Next."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from quintlas.core.question import Question, QuestionKind
from quintlas.core.session import AnswerResult
from quintlas.data.repository import CountryRepository
from quintlas.gui.question_text import fact_text, question_text
from quintlas.gui.theme.colors import ThemeColors
from quintlas.gui.widgets.answer_card import AnswerCard
from quintlas.gui.widgets.styling import set_style_property


class QuestionPanel(QWidget):
    answered = Signal(int)  # index of the clicked card
    next_clicked = Signal()

    def __init__(self, countries: CountryRepository, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._countries = countries
        self._question: Question | None = None
        self._text = QLabel(self)
        self._text.setObjectName("Question")
        self._feedback = QLabel(self)
        self._feedback.setObjectName("Feedback")
        self.cards = [AnswerCard(self) for _ in range(3)]
        for index, card in enumerate(self.cards):
            card.clicked.connect(lambda checked=False, chosen=index: self.answered.emit(chosen))

        self.next_button = QPushButton("Next", self)
        self.next_button.setObjectName("PrimaryButton")
        self.next_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.next_button.clicked.connect(self.next_clicked)
        # its place stays reserved, so nothing jumps when it appears
        policy = self.next_button.sizePolicy()
        policy.setRetainSizeWhenHidden(True)
        self.next_button.setSizePolicy(policy)

        cards = QHBoxLayout()
        cards.setSpacing(12)
        for card in self.cards:
            cards.addWidget(card, stretch=1)
        footer = QHBoxLayout()
        footer.addWidget(self._feedback, stretch=1)
        footer.addWidget(self.next_button)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        layout.addWidget(self._text, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addLayout(cards)
        layout.addLayout(footer)

    def show_question(self, question: Question) -> None:
        self._question = question
        self._text.setText(question_text(question.kind, self._countries[question.country_code]))
        for card, option in zip(self.cards, question.options, strict=True):
            if question.kind is QuestionKind.FLAG:
                card.show_flag(self._countries.flag_path(self._countries[option]))
            else:
                card.show_text(option)
        self._feedback.clear()
        self.next_button.hide()

    def show_result(self, result: AnswerResult, colors: ThemeColors, is_last: bool) -> None:
        for index, card in enumerate(self.cards):
            if index == result.right_index:
                look = "right"
            else:
                look = "wrong" if index == result.chosen_index else "other"
            card.show_result(look, colors, self._caption(index))
        self._feedback.setText(self._feedback_text(result))
        set_style_property(self._feedback, "result", "right" if result.is_right else "wrong")
        self.next_button.setText("See the result" if is_last else "Next")
        self.next_button.show()

    def _caption(self, index: int) -> str:
        """After the answer the flags get the names of their countries."""
        if self._question.kind is not QuestionKind.FLAG:
            return ""
        return self._countries[self._question.options[index]].name

    def _feedback_text(self, result: AnswerResult) -> str:
        parts = []
        if result.is_right:
            parts.append(f"Right!  +{result.points} points.")
        else:
            parts.append("Time is up!" if result.chosen_index is None else "Wrong!")
        if fact := fact_text(self._question.kind, self._countries[self._question.country_code]):
            parts.append(fact)
        if result.perfect_country:
            parts.append("Perfect country!")
        if result.life_gained:
            parts.append("You get a life back!")
        return "  ".join(parts)
