import sys
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLineEdit, QTextEdit, QPushButton,
                             QRadioButton, QLabel, QMessageBox,
                             QActionGroup, QAction)
from PyQt5.QtCore import QSettings

# ── Çeviriler ─────────────────────────────────────────────────────────────────

TRANSLATIONS = {
    "tr": {
        "window_title":    "YNCrypt",
        "key_label":       "ANAHTAR:",
        "encrypt":         "Şifrele",
        "decrypt":         "Çöz",
        "run":             "İŞLEMİ BAŞLAT",
        "err_title":       "Hata",
        "err_no_chars":    "chars.txt yok!",
        "err_char":        "Karakter yok: {e}",
        "menu_language":   "Dil",
    },
    "en": {
        "window_title":    "YNCrypt",
        "key_label":       "KEY:",
        "encrypt":         "Encrypt",
        "decrypt":         "Decrypt",
        "run":             "RUN",
        "err_title":       "Error",
        "err_no_chars":    "chars.txt not found!",
        "err_char":        "Character not found: {e}",
        "menu_language":   "Language",
    },
    "fr": {
        "window_title":    "YNCrypt",
        "key_label":       "CLÉ:",
        "encrypt":         "Chiffrer",
        "decrypt":         "Déchiffrer",
        "run":             "LANCER",
        "err_title":       "Erreur",
        "err_no_chars":    "chars.txt introuvable !",
        "err_char":        "Caractère introuvable : {e}",
        "menu_language":   "Langue",
    },
    "es": {
        "window_title":    "YNCrypt",
        "key_label":       "CLAVE:",
        "encrypt":         "Cifrar",
        "decrypt":         "Descifrar",
        "run":             "EJECUTAR",
        "err_title":       "Error",
        "err_no_chars":    "¡chars.txt no encontrado!",
        "err_char":        "Carácter no encontrado: {e}",
        "menu_language":   "Idioma",
    },
    "it": {
        "window_title":    "YNCrypt",
        "key_label":       "CHIAVE:",
        "encrypt":         "Cifra",
        "decrypt":         "Decifra",
        "run":             "AVVIA",
        "err_title":       "Errore",
        "err_no_chars":    "chars.txt non trovato!",
        "err_char":        "Carattere non trovato: {e}",
        "menu_language":   "Lingua",
    },
    "ru": {
        "window_title":    "YNCrypt",
        "key_label":       "КЛЮЧ:",
        "encrypt":         "Зашифровать",
        "decrypt":         "Расшифровать",
        "run":             "ЗАПУСТИТЬ",
        "err_title":       "Ошибка",
        "err_no_chars":    "chars.txt не найден!",
        "err_char":        "Символ не найден: {e}",
        "menu_language":   "Язык",
    },
}

# ── Ana Pencere ───────────────────────────────────────────────────────────────

class YNCrypt(QMainWindow):
    def __init__(self):
        super().__init__()

        self.settings = QSettings("YNCrypt", "YNCryptMain")
        self._current_lang = str(self.settings.value("language", "tr"))

        self.char_list = self.load_chars()

        central = QWidget()
        self.setCentralWidget(central)

        self._build_menubar()
        self.init_ui(central)
        self._retranslate_ui()

    # ── Translation helper ────────────────────────────────────────────────────

    def _t(self, key, **kw):
        text = TRANSLATIONS.get(self._current_lang, TRANSLATIONS["tr"]).get(key, key)
        return text.format(**kw) if kw else text

    # ── Menubar ───────────────────────────────────────────────────────────────

    def _build_menubar(self):
        mb = self.menuBar()
        mb.clear()

        self._lang_menu = mb.addMenu(self._t("menu_language"))
        lg = QActionGroup(self)
        lg.setExclusive(True)

        for key, label in [
            ("tr", "Türkçe"), ("en", "English"), ("fr", "Français"),
            ("es", "Español"), ("it", "Italiano"), ("ru", "Русский"),
        ]:
            act = QAction(label, self, checkable=True)
            act.setChecked(key == self._current_lang)
            act.triggered.connect(lambda checked, k=key: self._on_language(k))
            lg.addAction(act)
            self._lang_menu.addAction(act)

        self._lang_action_group = lg

    def _on_language(self, key: str):
        self._current_lang = key
        self.settings.setValue("language", key)
        self._retranslate_ui()

    # ── UI Build ──────────────────────────────────────────────────────────────

    def init_ui(self, central):
        self.setWindowIcon(QIcon("yncrypt.ico"))
        self.setGeometry(100, 100, 800, 300)

        main_layout = QVBoxLayout(central)
        top_layout  = QHBoxLayout()

        self.key_label = QLabel()
        top_layout.addWidget(self.key_label)

        self.key_input = QLineEdit()
        top_layout.addWidget(self.key_input)

        self.rb_enc = QRadioButton()
        self.rb_dec = QRadioButton()
        self.rb_enc.setChecked(True)
        top_layout.addWidget(self.rb_enc)
        top_layout.addWidget(self.rb_dec)

        self.btn_run = QPushButton()
        self.btn_run.clicked.connect(self.process)
        top_layout.addWidget(self.btn_run)

        main_layout.addLayout(top_layout)

        text_layout  = QHBoxLayout()
        self.input_box  = QTextEdit()
        self.output_box = QTextEdit()
        self.output_box.setReadOnly(True)
        text_layout.addWidget(self.input_box)
        text_layout.addWidget(self.output_box)
        main_layout.addLayout(text_layout)

    def _retranslate_ui(self):
        self.setWindowTitle(self._t("window_title"))
        self.key_label.setText(self._t("key_label"))
        self.rb_enc.setText(self._t("encrypt"))
        self.rb_dec.setText(self._t("decrypt"))
        self.btn_run.setText(self._t("run"))
        self._build_menubar()

    # ── Logic ─────────────────────────────────────────────────────────────────

    def load_chars(self):
        try:
            with open("chars.txt", "r", encoding="utf-8") as f:
                cl = [line.strip() for line in f]
            if " " not in cl:
                cl.append(" ")
            return cl
        except FileNotFoundError:
            return []

    def process(self):
        if not self.char_list:
            QMessageBox.critical(self, self._t("err_title"), self._t("err_no_chars"))
            return
        keyword = self.key_input.text().strip()
        text    = self.input_box.toPlainText().strip()
        mod     = "ş" if self.rb_enc.isChecked() else "ç"
        if not keyword or not text:
            return
        try:
            key_nums  = [self.char_list.index(c) for c in keyword]
            text_nums = [self.char_list.index(c) for c in text]
            res = ""
            for i in range(len(text)):
                sk  = key_nums[i % len(key_nums)]
                se  = text_nums[i]
                idx = (se + sk) % len(self.char_list) if mod == "ş" else (se - sk) % len(self.char_list)
                res += self.char_list[idx]
            self.output_box.setPlainText(res)
        except ValueError as e:
            QMessageBox.warning(self, self._t("err_title"), self._t("err_char", e=e))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon("yncrypt.ico"))
    window = YNCrypt()
    window.show()
    sys.exit(app.exec_())
