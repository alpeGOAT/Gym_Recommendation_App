import re
import sys
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Qt, Signal
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from main import (
    create_rules,
    get_exercise_recommendation,
    normalize_name,
    prepare_transactions,
)


THEMES = {
    "dark": {
        "window_bg": "#0F172A",
        "surface_bg": "#1E293B",
        "surface_alt": "#162032",
        "input_bg": "#0F172A",
        "border": "#334155",
        "border_focus": "#6366F1",
        "text_primary": "#F8FAFC",
        "text_secondary": "#94A3B8",
        "text_muted": "#64748B",
        "accent": "#6366F1",
        "accent_hover": "#4F46E5",
        "accent_pressed": "#4338CA",
        "accent_soft": "rgba(99, 102, 241, 0.18)",
        "secondary_bg": "#334155",
        "secondary_hover": "#475569",
        "row_hover": "#263449",
        "row_selected": "#312E81",
        "badge_bg": "#1E1B4B",
        "badge_text": "#A5B4FC",
        "lift_high": "#34D399",
        "lift_mid": "#60A5FA",
        "scrollbar": "#475569",
        "scrollbar_hover": "#64748B",
    },
    "light": {
        "window_bg": "#F1F5F9",
        "surface_bg": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "input_bg": "#FFFFFF",
        "border": "#CBD5E1",
        "border_focus": "#4F46E5",
        "text_primary": "#0F172A",
        "text_secondary": "#475569",
        "text_muted": "#64748B",
        "accent": "#4F46E5",
        "accent_hover": "#4338CA",
        "accent_pressed": "#3730A3",
        "accent_soft": "rgba(79, 70, 229, 0.10)",
        "secondary_bg": "#E2E8F0",
        "secondary_hover": "#CBD5E1",
        "row_hover": "#F1F5F9",
        "row_selected": "#E0E7FF",
        "badge_bg": "#EEF2FF",
        "badge_text": "#4338CA",
        "lift_high": "#059669",
        "lift_mid": "#2563EB",
        "scrollbar": "#CBD5E1",
        "scrollbar_hover": "#94A3B8",
    },
}


def build_stylesheet(theme_name: str) -> str:
    t = THEMES[theme_name]
    return f"""
    QMainWindow, QWidget#CentralWidget {{
        background-color: {t["window_bg"]};
        color: {t["text_primary"]};
        font-family: "Segoe UI", sans-serif;
        font-size: 13px;
    }}

    QFrame#Card {{
        background-color: {t["surface_bg"]};
        border: 1px solid {t["border"]};
        border-radius: 12px;
    }}

    QFrame#InfoBox {{
        background-color: {t["surface_alt"]};
        border: 1px solid {t["border"]};
        border-radius: 8px;
    }}

    QLabel {{
        color: {t["text_primary"]};
        background: transparent;
    }}

    QLabel#AppTitle {{
        font-size: 22px;
        font-weight: 700;
        color: {t["text_primary"]};
    }}

    QLabel#Subtitle {{
        font-size: 13px;
        color: {t["text_secondary"]};
    }}

    QLabel#SectionTitle {{
        font-size: 15px;
        font-weight: 600;
        color: {t["text_primary"]};
    }}

    QLabel#MutedText {{
        font-size: 12px;
        color: {t["text_secondary"]};
    }}

    QLabel#DisclaimerText {{
        font-size: 11px;
        color: {t["text_muted"]};
    }}

    QLabel#Badge {{
        background-color: {t["badge_bg"]};
        color: {t["badge_text"]};
        border-radius: 10px;
        padding: 3px 10px;
        font-size: 12px;
        font-weight: 600;
    }}

    QLabel#StatusLabel {{
        font-size: 12px;
        color: {t["text_secondary"]};
        padding: 2px 4px;
    }}

    QLineEdit {{
        background-color: {t["input_bg"]};
        color: {t["text_primary"]};
        border: 1px solid {t["border"]};
        border-radius: 8px;
        padding: 9px 12px;
        font-size: 13px;
        selection-background-color: {t["accent"]};
    }}

    QLineEdit:focus {{
        border: 1.5px solid {t["border_focus"]};
    }}

    QLineEdit:disabled {{
        color: {t["text_muted"]};
        background-color: {t["surface_alt"]};
    }}

    QListWidget {{
        background-color: {t["input_bg"]};
        color: {t["text_primary"]};
        border: 1px solid {t["border"]};
        border-radius: 8px;
        padding: 4px;
        outline: 0;
        font-size: 13px;
    }}

    QListWidget::item {{
        padding: 8px 10px;
        border-radius: 6px;
        margin: 1px 0px;
    }}

    QListWidget::item:hover {{
        background-color: {t["row_hover"]};
    }}

    QListWidget::item:selected {{
        background-color: {t["row_selected"]};
        color: {t["text_primary"]};
        font-weight: 600;
    }}

    QTableWidget {{
        background-color: {t["input_bg"]};
        color: {t["text_primary"]};
        border: 1px solid {t["border"]};
        border-radius: 8px;
        gridline-color: {t["border"]};
        outline: 0;
        font-size: 13px;
        selection-background-color: {t["row_selected"]};
        selection-color: {t["text_primary"]};
    }}

    QTableWidget::item {{
        padding: 8px 10px;
        border-bottom: 1px solid {t["border"]};
    }}

    QTableWidget::item:hover {{
        background-color: {t["row_hover"]};
    }}

    QHeaderView::section {{
        background-color: {t["surface_alt"]};
        color: {t["text_secondary"]};
        padding: 10px 10px;
        border: none;
        border-bottom: 1px solid {t["border"]};
        font-weight: 600;
        font-size: 12px;
    }}

    QPushButton#PrimaryButton {{
        background-color: {t["accent"]};
        color: #FFFFFF;
        border: none;
        border-radius: 8px;
        padding: 9px 18px;
        font-weight: 600;
        font-size: 13px;
    }}

    QPushButton#PrimaryButton:hover {{
        background-color: {t["accent_hover"]};
    }}

    QPushButton#PrimaryButton:pressed {{
        background-color: {t["accent_pressed"]};
    }}

    QPushButton#PrimaryButton:disabled {{
        background-color: {t["secondary_bg"]};
        color: {t["text_muted"]};
    }}

    QPushButton#SecondaryButton {{
        background-color: {t["secondary_bg"]};
        color: {t["text_primary"]};
        border: none;
        border-radius: 8px;
        padding: 9px 16px;
        font-weight: 500;
        font-size: 13px;
    }}

    QPushButton#SecondaryButton:hover {{
        background-color: {t["secondary_hover"]};
    }}

    QPushButton#SecondaryButton:disabled {{
        color: {t["text_muted"]};
    }}

    QPushButton#ThemeButton, QPushButton#LangButton {{
        background-color: {t["surface_bg"]};
        color: {t["text_primary"]};
        border: 1px solid {t["border"]};
        border-radius: 8px;
        padding: 7px 14px;
        font-weight: 600;
        font-size: 12px;
    }}

    QPushButton#ThemeButton:hover, QPushButton#LangButton:hover {{
        background-color: {t["row_hover"]};
        border-color: {t["border_focus"]};
    }}

    QProgressBar {{
        background-color: {t["surface_alt"]};
        border: none;
        border-radius: 3px;
        max-height: 6px;
    }}

    QProgressBar::chunk {{
        background-color: {t["accent"]};
        border-radius: 3px;
    }}

    QScrollBar:horizontal {{
        background: transparent;
        height: 8px;
        margin: 0px 4px 2px 4px;
    }}

    QScrollBar::handle:horizontal {{
        background: {t["scrollbar"]};
        border-radius: 4px;
        min-width: 24px;
    }}

    QScrollBar::handle:horizontal:hover {{
        background: {t["scrollbar_hover"]};
    }}

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 4px 2px 4px 0px;
    }}

    QScrollBar::handle:vertical {{
        background: {t["scrollbar"]};
        border-radius: 4px;
        min-height: 24px;
    }}

    QScrollBar::handle:vertical:hover {{
        background: {t["scrollbar_hover"]};
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    """


TRANSLATIONS = {
    "tr": {
        "window_title": "Gym Recommendation System",
        "app_title": "Gym Recommendation System",
        "subtitle": "Bir egzersiz seçerek geçmiş antrenman verilerine dayalı öneriler alın.",
        "lang_button": "🌐 EN",
        "theme_light": "☀ Açık Tema",
        "theme_dark": "🌙 Koyu Tema",
        "selection_title": "Egzersiz Seçimi",
        "exercise_count": "{count} egzersiz",
        "search_placeholder": "Egzersiz ara... (örn. Bench Press)",
        "recommend_btn": "Öneri Getir",
        "clear_btn": "Temizle",
        "results_title": "Öneriler",
        "results_title_for": "Öneriler — {exercise}",
        "waiting_selection": "Seçim bekleniyor",
        "rec_count": "{count} öneri",
        "col_exercise": "Önerilen Egzersiz",
        "col_support": "Support (%)",
        "col_confidence": "Confidence (%)",
        "col_lift": "Lift",
        "metrics_info": (
            "<b>Support:</b> Her iki egzersizi içeren antrenmanların tüm antrenmanlara oranı.<br>"
            "<b>Confidence:</b> Seçilen egzersizin yapıldığı antrenmanlarda önerilen egzersizin görülme oranı.<br>"
            "<b>Lift:</b> Önerilen egzersizin seçilen egzersizle birlikte görülme gücünü gösterir (1 üzeri pozitif ilişki)."
        ),
        "disclaimer": (
            "Not: Öneriler veri setindeki örüntüleri yansıtır; kişiselleştirilmiş antrenman reçetesi değildir."
        ),
        "status_loading": "Veri yükleniyor ve öneri kuralları hazırlanıyor...",
        "status_ready": "Hazır • {workouts} antrenman • {exercises} egzersiz • {rules} kural",
        "status_no_rules": "Veri yüklendi ancak mevcut eşiklerle öneri kuralı bulunamadı.",
        "status_load_error": "Veri yüklenemedi.",
        "status_no_rec_for": "{exercise} için mevcut eşiklerde öneri bulunamadı.",
        "status_found_recs": (
            "{exercise} için {count} öneri bulundu. "
            "Sonuçlar lift, ardından confidence değerine göre sıralandı."
        ),
        "status_cleared": "Yeni bir egzersiz seçebilirsiniz.",
        "dialog_error_title": "Veri Yükleme Hatası",
        "dialog_select_title": "Egzersiz Seç",
        "dialog_select_msg": "Önce listeden bir egzersiz seçin.",
    },
    "en": {
        "window_title": "Gym Recommendation System",
        "app_title": "Gym Recommendation System",
        "subtitle": "Select an exercise to get recommendations based on past workout data.",
        "lang_button": "🌐 TR",
        "theme_light": "☀ Light Mode",
        "theme_dark": "🌙 Dark Mode",
        "selection_title": "Exercise Selection",
        "exercise_count": "{count} exercises",
        "search_placeholder": "Search exercises... (e.g. Bench Press)",
        "recommend_btn": "Get Recommendations",
        "clear_btn": "Clear",
        "results_title": "Recommendations",
        "results_title_for": "Recommendations — {exercise}",
        "waiting_selection": "Waiting for selection",
        "rec_count": "{count} recommendations",
        "col_exercise": "Recommended Exercise",
        "col_support": "Support (%)",
        "col_confidence": "Confidence (%)",
        "col_lift": "Lift",
        "metrics_info": (
            "<b>Support:</b> Percentage of all workouts containing both exercises.<br>"
            "<b>Confidence:</b> Percentage of workouts with your selected exercise that also contain the recommended exercise.<br>"
            "<b>Lift:</b> How much more common the recommended exercise is alongside your selection (above 1 indicates a positive association)."
        ),
        "disclaimer": (
            "Note: Recommendations reflect patterns in the dataset; they are not personalized training prescriptions."
        ),
        "status_loading": "Loading data and generating recommendation rules...",
        "status_ready": "Ready • {workouts} workouts • {exercises} exercises • {rules} rules",
        "status_no_rules": "Data loaded, but no recommendation rules were found with the current thresholds.",
        "status_load_error": "Failed to load data.",
        "status_no_rec_for": "No recommendations found for {exercise} with the current thresholds.",
        "status_found_recs": (
            "Found {count} recommendations for {exercise}. "
            "Results are sorted by lift, then confidence."
        ),
        "status_cleared": "You can choose a new exercise.",
        "dialog_error_title": "Data Loading Error",
        "dialog_select_title": "Select Exercise",
        "dialog_select_msg": "Please select an exercise from the list first.",
    },
}


def format_exercise_name(name: str) -> str:
    cleaned = " ".join(str(name).split())
    cleaned = re.sub(r"\(\s+", "(", cleaned)
    cleaned = re.sub(r"\s+\)", ")", cleaned)
    return re.sub(
        r"[A-Za-zÇĞİÖŞÜçğıöşü]+",
        lambda match: match.group(0)[0].upper() + match.group(0)[1:].lower(),
        cleaned,
    )


def resolve_data_path() -> Path:
    base_dir = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    candidate = base_dir / "weightlifting_721_workouts.csv"
    if candidate.exists():
        return candidate
    return Path(__file__).resolve().parent / "weightlifting_721_workouts.csv"


class DataLoaderWorker(QObject):
    finished = Signal(object, list, int)
    error = Signal(str)

    def run(self):
        try:
            file_path = resolve_data_path()
            transactions = prepare_transactions(file_path)
            rules, exercise_names = create_rules(
                transactions,
                min_support=0.02,
                min_confidence=0.2,
            )
            self.finished.emit(rules, exercise_names, len(transactions))
        except Exception as exc:
            self.error.emit(str(exc))


class GymRecommendationWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gym Recommendation System")
        self.resize(1120, 700)
        self.setMinimumSize(880, 580)

        self.current_theme = "dark"
        self.current_lang = "tr"
        self.rules = None
        self.exercise_names: list[str] = []
        self.filtered_names: list[str] = []
        self.last_selected_exercise: str | None = None
        self.last_rec_count: int | None = None
        self.status_key = "status_loading"
        self.status_kwargs: dict = {}

        self._loader_thread: QThread | None = None
        self._loader_worker: DataLoaderWorker | None = None

        self._build_ui()
        self._apply_theme(self.current_theme)
        self._apply_language(self.current_lang)
        self._start_loading_data()

    def _build_ui(self):
        central = QWidget()
        central.setObjectName("CentralWidget")
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(24, 20, 24, 16)
        root_layout.setSpacing(16)

        # Header
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        title_col = QVBoxLayout()
        title_col.setSpacing(3)

        self.title_label = QLabel()
        self.title_label.setObjectName("AppTitle")
        self.subtitle_label = QLabel()
        self.subtitle_label.setObjectName("Subtitle")

        title_col.addWidget(self.title_label)
        title_col.addWidget(self.subtitle_label)

        header_layout.addLayout(title_col, 1)

        self.lang_button = QPushButton()
        self.lang_button.setObjectName("LangButton")
        self.lang_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lang_button.clicked.connect(self._toggle_language)
        header_layout.addWidget(self.lang_button, 0, Qt.AlignmentFlag.AlignVCenter)

        self.theme_button = QPushButton()
        self.theme_button.setObjectName("ThemeButton")
        self.theme_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_button.clicked.connect(self._toggle_theme)
        header_layout.addWidget(self.theme_button, 0, Qt.AlignmentFlag.AlignVCenter)

        root_layout.addLayout(header_layout)

        # Loading indicator
        self.loading_bar = QProgressBar()
        self.loading_bar.setRange(0, 0)
        self.loading_bar.setTextVisible(False)
        root_layout.addWidget(self.loading_bar)

        # Main separated cards container
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(22)

        # Left card: Exercise selection
        left_card = QFrame()
        left_card.setObjectName("Card")
        left_card.setMinimumWidth(340)
        left_layout = QVBoxLayout(left_card)
        left_layout.setContentsMargins(20, 20, 20, 20)
        left_layout.setSpacing(14)

        left_header_widget = QWidget()
        left_header_widget.setFixedHeight(32)
        left_header = QHBoxLayout(left_header_widget)
        left_header.setContentsMargins(0, 0, 0, 0)
        left_header.setSpacing(10)

        self.left_title = QLabel()
        self.left_title.setObjectName("SectionTitle")
        self.count_badge = QLabel()
        self.count_badge.setObjectName("Badge")
        self.count_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.count_badge.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        left_header.addWidget(self.left_title, 1, Qt.AlignmentFlag.AlignVCenter)
        left_header.addWidget(self.count_badge, 0, Qt.AlignmentFlag.AlignVCenter)
        left_layout.addWidget(left_header_widget)

        self.search_input = QLineEdit()
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setEnabled(False)
        self.search_input.textChanged.connect(self._filter_exercises)
        self.search_input.returnPressed.connect(self._on_search_enter)
        left_layout.addWidget(self.search_input)

        self.exercise_list = QListWidget()
        self.exercise_list.setEnabled(False)
        self.exercise_list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.exercise_list.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.exercise_list.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.exercise_list.itemClicked.connect(lambda _: self.show_recommendations())
        self.exercise_list.itemDoubleClicked.connect(lambda _: self.show_recommendations())
        left_layout.addWidget(self.exercise_list, 1)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.recommend_button = QPushButton()
        self.recommend_button.setObjectName("PrimaryButton")
        self.recommend_button.setFixedHeight(38)
        self.recommend_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.recommend_button.setEnabled(False)
        self.recommend_button.clicked.connect(self.show_recommendations)

        self.clear_button = QPushButton()
        self.clear_button.setObjectName("SecondaryButton")
        self.clear_button.setFixedHeight(38)
        self.clear_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_button.setEnabled(False)
        self.clear_button.clicked.connect(self.clear_selection)

        btn_row.addWidget(self.recommend_button, 1)
        btn_row.addWidget(self.clear_button, 0)
        left_layout.addLayout(btn_row)

        # Right card: Recommendations
        right_card = QFrame()
        right_card.setObjectName("Card")
        right_card.setMinimumWidth(480)
        right_layout = QVBoxLayout(right_card)
        right_layout.setContentsMargins(20, 20, 20, 20)
        right_layout.setSpacing(14)

        right_header_widget = QWidget()
        right_header_widget.setFixedHeight(32)
        right_header = QHBoxLayout(right_header_widget)
        right_header.setContentsMargins(0, 0, 0, 0)
        right_header.setSpacing(10)

        self.results_title = QLabel()
        self.results_title.setObjectName("SectionTitle")
        self.results_title.setSizePolicy(
            QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred
        )
        self.result_count_badge = QLabel()
        self.result_count_badge.setObjectName("Badge")
        self.result_count_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_count_badge.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        right_header.addWidget(self.results_title, 1, Qt.AlignmentFlag.AlignVCenter)
        right_header.addWidget(self.result_count_badge, 0, Qt.AlignmentFlag.AlignVCenter)
        right_layout.addWidget(right_header_widget)

        self.results_table = QTableWidget(0, 4)
        self.results_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.results_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.results_table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.results_table.setShowGrid(False)
        self.results_table.setWordWrap(False)
        self.results_table.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.verticalHeader().setDefaultSectionSize(44)

        header = self.results_table.horizontalHeader()
        header.setHighlightSections(False)
        header.setMinimumSectionSize(85)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        right_layout.addWidget(self.results_table, 1)

        # Metrics explanation box
        info_box = QFrame()
        info_box.setObjectName("InfoBox")
        info_layout = QVBoxLayout(info_box)
        info_layout.setContentsMargins(14, 12, 14, 12)
        info_layout.setSpacing(6)

        self.metrics_label = QLabel()
        self.metrics_label.setObjectName("MutedText")
        self.metrics_label.setWordWrap(True)

        self.disclaimer_label = QLabel()
        self.disclaimer_label.setObjectName("DisclaimerText")
        self.disclaimer_label.setWordWrap(True)

        info_layout.addWidget(self.metrics_label)
        info_layout.addWidget(self.disclaimer_label)
        right_layout.addWidget(info_box)

        content_layout.addWidget(left_card, 4)
        content_layout.addWidget(right_card, 6)
        root_layout.addLayout(content_layout, 1)

        # Footer status bar
        self.status_label = QLabel()
        self.status_label.setObjectName("StatusLabel")
        self.status_label.setWordWrap(True)
        root_layout.addWidget(self.status_label)

    def _t(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS[self.current_lang][key]
        return text.format(**kwargs) if kwargs else text

    def _set_status(self, key: str, **kwargs):
        self.status_key = key
        self.status_kwargs = kwargs
        self.status_label.setText(self._t(key, **kwargs))

    def _apply_language(self, lang: str):
        self.current_lang = lang
        self.setWindowTitle(self._t("window_title"))
        self.title_label.setText(self._t("app_title"))
        self.subtitle_label.setText(self._t("subtitle"))
        self.lang_button.setText(self._t("lang_button"))
        self.theme_button.setText(
            self._t("theme_light") if self.current_theme == "dark" else self._t("theme_dark")
        )
        self.left_title.setText(self._t("selection_title"))
        self.count_badge.setText(self._t("exercise_count", count=len(self.filtered_names)))
        self.search_input.setPlaceholderText(self._t("search_placeholder"))
        self.recommend_button.setText(self._t("recommend_btn"))
        self.clear_button.setText(self._t("clear_btn"))
        headers = [
            (self._t("col_exercise"), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
            (self._t("col_support"), Qt.AlignmentFlag.AlignCenter),
            (self._t("col_confidence"), Qt.AlignmentFlag.AlignCenter),
            (self._t("col_lift"), Qt.AlignmentFlag.AlignCenter),
        ]
        for col_idx, (text, alignment) in enumerate(headers):
            item = QTableWidgetItem(text)
            item.setTextAlignment(alignment)
            self.results_table.setHorizontalHeaderItem(col_idx, item)
        self.metrics_label.setText(self._t("metrics_info"))
        self.disclaimer_label.setText(self._t("disclaimer"))

        if self.last_selected_exercise:
            display_name = format_exercise_name(self.last_selected_exercise)
            self.results_title.setText(
                self._t("results_title_for", exercise=display_name)
            )
            self.result_count_badge.setText(
                self._t("rec_count", count=self.last_rec_count or 0)
            )
        else:
            self.results_title.setText(self._t("results_title"))
            self.result_count_badge.setText(self._t("waiting_selection"))

        self.status_label.setText(self._t(self.status_key, **self.status_kwargs))

    def _toggle_language(self):
        next_lang = "en" if self.current_lang == "tr" else "tr"
        self._apply_language(next_lang)

    def _apply_theme(self, theme_name: str):
        self.current_theme = theme_name
        self.setStyleSheet(build_stylesheet(theme_name))
        self.theme_button.setText(
            self._t("theme_light") if theme_name == "dark" else self._t("theme_dark")
        )

        if self.last_selected_exercise:
            self._populate_recommendations(self.last_selected_exercise)

    def _toggle_theme(self):
        next_theme = "light" if self.current_theme == "dark" else "dark"
        self._apply_theme(next_theme)

    def _start_loading_data(self):
        self._loader_thread = QThread(self)
        self._loader_worker = DataLoaderWorker()
        self._loader_worker.moveToThread(self._loader_thread)

        self._loader_thread.started.connect(self._loader_worker.run)
        self._loader_worker.finished.connect(self._on_data_loaded)
        self._loader_worker.error.connect(self._on_data_error)
        self._loader_worker.finished.connect(self._loader_thread.quit)
        self._loader_worker.error.connect(self._loader_thread.quit)
        self._loader_thread.finished.connect(self._loader_worker.deleteLater)
        self._loader_thread.finished.connect(self._loader_thread.deleteLater)

        self._loader_thread.start()

    def _on_data_loaded(self, rules, exercise_names: list[str], workout_count: int):
        self.loading_bar.hide()
        self.rules = rules
        self.exercise_names = sorted(
            exercise_names, key=lambda name: normalize_name(format_exercise_name(name))
        )

        self.search_input.setEnabled(True)
        self.exercise_list.setEnabled(True)
        self.recommend_button.setEnabled(True)
        self.clear_button.setEnabled(True)

        self._filter_exercises()

        if self.rules.empty:
            self._set_status("status_no_rules")
        else:
            self._set_status(
                "status_ready",
                workouts=workout_count,
                exercises=len(self.exercise_names),
                rules=len(self.rules),
            )

        self.search_input.setFocus()

    def _on_data_error(self, message: str):
        self.loading_bar.hide()
        self._set_status("status_load_error")
        QMessageBox.critical(self, self._t("dialog_error_title"), message)

    def _filter_exercises(self):
        query = normalize_name(self.search_input.text())
        self.filtered_names = [
            name
            for name in self.exercise_names
            if query in normalize_name(format_exercise_name(name))
        ]

        self.exercise_list.clear()
        self.exercise_list.addItems(
            [format_exercise_name(name) for name in self.filtered_names]
        )
        self.count_badge.setText(self._t("exercise_count", count=len(self.filtered_names)))

    def _on_search_enter(self):
        if self.exercise_list.count() > 0:
            if self.exercise_list.currentRow() < 0:
                self.exercise_list.setCurrentRow(0)
            self.show_recommendations()

    def show_recommendations(self):
        current_row = self.exercise_list.currentRow()
        if current_row < 0 or current_row >= len(self.filtered_names):
            QMessageBox.information(
                self, self._t("dialog_select_title"), self._t("dialog_select_msg")
            )
            return

        exercise_name = self.filtered_names[current_row]
        self._populate_recommendations(exercise_name)

    def _populate_recommendations(self, exercise_name: str):
        if self.rules is None:
            return

        self.last_selected_exercise = exercise_name
        display_name = format_exercise_name(exercise_name)
        recommendations = get_exercise_recommendation(
            exercise_name, self.rules, top_n=5
        )

        self.results_table.setRowCount(0)
        self.results_title.setText(self._t("results_title_for", exercise=display_name))

        if recommendations.empty:
            self.last_rec_count = 0
            self.result_count_badge.setText(self._t("rec_count", count=0))
            self._set_status("status_no_rec_for", exercise=display_name)
            return

        palette = THEMES[self.current_theme]
        bold_font = QFont("Segoe UI", 10, QFont.Weight.DemiBold)

        self.results_table.setRowCount(len(recommendations))
        for row_idx, (_, row) in enumerate(recommendations.iterrows()):
            name_item = QTableWidgetItem(
                format_exercise_name(str(row["consequents_text"]))
            )
            name_item.setFont(bold_font)

            support_item = QTableWidgetItem(f'{row["support"] * 100:.1f}%')
            support_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            confidence_item = QTableWidgetItem(f'{row["confidence"] * 100:.1f}%')
            confidence_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            lift_val = float(row["lift"])
            lift_item = QTableWidgetItem(f"{lift_val:.3f}")
            lift_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            lift_item.setFont(bold_font)
            lift_color = palette["lift_high"] if lift_val >= 2.0 else palette["lift_mid"]
            lift_item.setForeground(QColor(lift_color))

            self.results_table.setItem(row_idx, 0, name_item)
            self.results_table.setItem(row_idx, 1, support_item)
            self.results_table.setItem(row_idx, 2, confidence_item)
            self.results_table.setItem(row_idx, 3, lift_item)

        self.last_rec_count = len(recommendations)
        self.result_count_badge.setText(
            self._t("rec_count", count=len(recommendations))
        )
        self._set_status(
            "status_found_recs",
            exercise=display_name,
            count=len(recommendations),
        )

    def clear_selection(self):
        self.last_selected_exercise = None
        self.last_rec_count = None
        self.search_input.clear()
        self.exercise_list.clearSelection()
        self.exercise_list.setCurrentRow(-1)
        self.results_table.setRowCount(0)
        self.results_title.setText(self._t("results_title"))
        self.result_count_badge.setText(self._t("waiting_selection"))
        self._set_status("status_cleared")
        self.search_input.setFocus()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = GymRecommendationWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
