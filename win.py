import sys, ctypes, winreg
from PyQt5.QtCore import Qt, QSettings, QTimer
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import (
    QApplication, QHBoxLayout, QVBoxLayout, QWidget, QMainWindow,
    QActionGroup
)
from qfluentwidgets import (
    LineEdit, TextEdit, PrimaryPushButton, RadioButton,
    SubtitleLabel, MessageBox, setTheme, Theme,
    setThemeColor, CaptionLabel, isDarkTheme,
    RoundMenu, Action, FluentIcon
)

# ── Registry helpers ──────────────────────────────────────────────────────────

def _reg_dword(hive, path, name, default=None):
    try:
        key = winreg.OpenKey(hive, path)
        val, _ = winreg.QueryValueEx(key, name)
        winreg.CloseKey(key)
        return val
    except Exception:
        return default

def _get_system_theme() -> str:
    val = _reg_dword(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
        "AppsUseLightTheme", default=1
    )
    return "dark" if val == 0 else "light"

def _get_accent_color() -> str:
    val = _reg_dword(
        winreg.HKEY_CURRENT_USER,
        r"Software\Microsoft\Windows\DWM",
        "AccentColor", default=None
    )
    if val is None:
        return "#0078d4"
    val = val & 0xFFFFFFFF
    b = (val >> 16) & 0xFF
    g = (val >> 8) & 0xFF
    r = val & 0xFF
    return f"#{r:02X}{g:02X}{b:02X}"

# ── Çeviriler ─────────────────────────────────────────────────────────────────

TRANSLATIONS = {
    "tr": {
        "window_title": "YNCrypt",
        "key_ph": "Anahtar Kelime Giriniz...",
        "encrypt": "Şifrele",
        "decrypt": "Çöz",
        "run": "İşlemi Başlat",
        "input_label": "Giriş Metni",
        "output_label": "Sonuç",
        "err_no_chars": "chars.txt bulunamadı!",
        "err_char_missing": "'{c}' karakteri listede yok.",
        "err_title": "Hata",
        "menu_theme": "Tema",
        "theme_dark": "Koyu",
        "theme_light": "Açık",
        "theme_auto": "Otomatik (Sistem)",
        "menu_language": "Dil",
    },
    "en": {
        "window_title": "YNCrypt",
        "key_ph": "Enter Keyword...",
        "encrypt": "Encrypt",
        "decrypt": "Decrypt",
        "run": "Run",
        "input_label": "Input Text",
        "output_label": "Result",
        "err_no_chars": "chars.txt not found!",
        "err_char_missing": "Character '{c}' not in list.",
        "err_title": "Error",
        "menu_theme": "Theme",
        "theme_dark": "Dark",
        "theme_light": "Light",
        "theme_auto": "Auto (System)",
        "menu_language": "Language",
    },
    "fr": {
        "window_title": "YNCrypt",
        "key_ph": "Entrez le mot-clé...",
        "encrypt": "Chiffrer",
        "decrypt": "Déchiffrer",
        "run": "Lancer",
        "input_label": "Texte d'entrée",
        "output_label": "Résultat",
        "err_no_chars": "chars.txt introuvable !",
        "err_char_missing": "Caractère '{c}' absent de la liste.",
        "err_title": "Erreur",
        "menu_theme": "Thème",
        "theme_dark": "Sombre",
        "theme_light": "Clair",
        "theme_auto": "Auto (Système)",
        "menu_language": "Langue",
    },
    "es": {
        "window_title": "YNCrypt",
        "key_ph": "Ingrese la palabra clave...",
        "encrypt": "Cifrar",
        "decrypt": "Descifrar",
        "run": "Ejecutar",
        "input_label": "Texto de entrada",
        "output_label": "Resultado",
        "err_no_chars": "¡chars.txt no encontrado!",
        "err_char_missing": "Carácter '{c}' no está en la lista.",
        "err_title": "Error",
        "menu_theme": "Tema",
        "theme_dark": "Oscuro",
        "theme_light": "Claro",
        "theme_auto": "Auto (Sistema)",
        "menu_language": "Idioma",
    },
    "ru": {
        "window_title": "YNCrypt",
        "key_ph": "Введите ключевое слово...",
        "encrypt": "Зашифровать",
        "decrypt": "Расшифровать",
        "run": "Запустить",
        "input_label": "Входной текст",
        "output_label": "Результат",
        "err_no_chars": "chars.txt не найден!",
        "err_char_missing": "Символ '{c}' отсутствует в списке.",
        "err_title": "Ошибка",
        "menu_theme": "Тема",
        "theme_dark": "Тёмная",
        "theme_light": "Светлая",
        "theme_auto": "Авто (Система)",
        "menu_language": "Язык",
    },
    "it": {
        "window_title": "YNCrypt",
        "key_ph": "Inserisci la parola chiave...",
        "encrypt": "Cifra",
        "decrypt": "Decifra",
        "run": "Avvia",
        "input_label": "Testo di input",
        "output_label": "Risultato",
        "err_no_chars": "chars.txt non trovato!",
        "err_char_missing": "Carattere '{c}' non presente nella lista.",
        "err_title": "Errore",
        "menu_theme": "Tema",
        "theme_dark": "Scuro",
        "theme_light": "Chiaro",
        "theme_auto": "Auto (Sistema)",
        "menu_language": "Lingua",
    },
}

# ── Ana Pencere ───────────────────────────────────────────────────────────────

class YNCrypt(QMainWindow):
    def __init__(self):
        super().__init__()

        self.settings = QSettings("YNCrypt", "YNCrypt")
        self._current_lang = str(self.settings.value("language", "tr"))
        self._current_theme = str(self.settings.value("theme", "auto"))

        setThemeColor(_get_accent_color())

        self.menuBar().setNativeMenuBar(False)
        self._apply_theme(self._current_theme)

        self.char_list = self._load_chars()

        central = QWidget()
        self.setCentralWidget(central)

        self._build_menubar()
        self._build_ui(central)
        self._retranslate_ui()

    # ── Translation helper ────────────────────────────────────────────────────

    def _t(self, key, **kw):
        text = TRANSLATIONS.get(self._current_lang, TRANSLATIONS["tr"]).get(key, key)
        return text.format(**kw) if kw else text

    # ── Theme ─────────────────────────────────────────────────────────────────

    def _apply_theme(self, theme_str):
        self._current_theme = theme_str
        if theme_str == "dark":
            setTheme(Theme.DARK)
        elif theme_str == "light":
            setTheme(Theme.LIGHT)
        else:  # auto
            sys_t = _get_system_theme()
            setTheme(Theme.DARK if sys_t == "dark" else Theme.LIGHT)

        is_dark = isDarkTheme()
        bg_color = "#1a1a1a" if is_dark else "#f3f3f3"

        if is_dark:
            mb_style = """
                QMenuBar {
                    background-color: transparent;
                    color: white;
                    padding: 0px;
                }
                QMenuBar::item {
                    background: transparent;
                    padding: 6px 12px;
                    border-radius: 4px;
                }
                QMenuBar::item:selected {
                    background: rgba(255, 255, 255, 0.1);
                }
                QMenuBar::item:pressed {
                    background: rgba(255, 255, 255, 0.15);
                }
            """
            widget_style = """
                SubtitleLabel { color: #ffffff; }
                CaptionLabel  { color: #aaaaaa; }
                RadioButton   { color: #ffffff; }
            """
        else:
            mb_style = """
                QMenuBar {
                    background-color: transparent;
                    color: black;
                    padding: 0px;
                }
                QMenuBar::item {
                    background: transparent;
                    padding: 6px 12px;
                    border-radius: 4px;
                }
                QMenuBar::item:selected {
                    background: rgba(0, 0, 0, 0.05);
                }
                QMenuBar::item:pressed {
                    background: rgba(0, 0, 0, 0.1);
                }
            """
            widget_style = """
                SubtitleLabel { color: #000000; }
                CaptionLabel  { color: #666666; }
                RadioButton   { color: #000000; }
            """

        self.setStyleSheet(f"YNCrypt {{ background-color: {bg_color}; }}\n" + widget_style)
        self.menuBar().setStyleSheet(mb_style)
        self._set_title_bar_dark(is_dark)

    def _set_title_bar_dark(self, dark):
        try:
            hwnd = int(self.winId())
            value = ctypes.c_int(1 if dark else 0)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 20, ctypes.byref(value), ctypes.sizeof(value)
            )
        except Exception:
            pass

    # ── Menubar ───────────────────────────────────────────────────────────────

    def _build_menubar(self):
        mb = self.menuBar()
        mb.setMinimumHeight(32)

        if hasattr(self, "theme_menu") and self.theme_menu:
            self.theme_menu.deleteLater()
            self.theme_menu = None
        if hasattr(self, "lang_menu") and self.lang_menu:
            self.lang_menu.deleteLater()
            self.lang_menu = None

        mb.clear()

        # ── Theme menu ────────────────────────────────────────────────────────
        self.theme_menu = RoundMenu(self._t("menu_theme"), self)
        self.theme_menu.setIcon(FluentIcon.PALETTE)

        tg = QActionGroup(self)
        tg.setExclusive(True)

        theme_icons = {
            "auto":  FluentIcon.SYNC,
            "light": FluentIcon.BRIGHTNESS,
            "dark":  FluentIcon.QUIET_HOURS,
        }

        for k, lk in [("auto", "theme_auto"), ("light", "theme_light"), ("dark", "theme_dark")]:
            is_sel = (str(k) == str(self._current_theme))
            icon = FluentIcon.ACCEPT if is_sel else theme_icons[k]
            act = Action(icon, self._t(lk), self, checkable=True)
            act.setChecked(is_sel)
            act.triggered.connect(lambda checked, val=k: self._on_theme(val))
            tg.addAction(act)
            self.theme_menu.addAction(act)

        self.theme_menu.aboutToHide.connect(
            lambda: QTimer.singleShot(50, lambda: mb.setActiveAction(None))
        )
        mb.addMenu(self.theme_menu)

        # ── Language menu ─────────────────────────────────────────────────────
        self.lang_menu = RoundMenu(self._t("menu_language"), self)
        self.lang_menu.setIcon(FluentIcon.LANGUAGE)

        lg = QActionGroup(self)
        lg.setExclusive(True)

        for k, label in [
            ("tr", "Türkçe"), ("en", "English"), ("fr", "Français"),
            ("es", "Español"), ("it", "Italiano"), ("ru", "Русский"),
        ]:
            is_sel = (str(k) == str(self._current_lang))
            icon = FluentIcon.ACCEPT if is_sel else FluentIcon.GLOBE
            act = Action(icon, label, self, checkable=True)
            act.setChecked(is_sel)
            act.triggered.connect(lambda checked, val=k: self._on_language(val))
            lg.addAction(act)
            self.lang_menu.addAction(act)

        self.lang_menu.aboutToHide.connect(
            lambda: QTimer.singleShot(50, lambda: mb.setActiveAction(None))
        )
        mb.addMenu(self.lang_menu)

    def _on_theme(self, theme):
        self._current_theme = str(theme)
        self.settings.setValue("theme", self._current_theme)
        self.settings.sync()
        self._apply_theme(self._current_theme)
        self._build_menubar()

    def _on_language(self, lang):
        self._current_lang = lang
        self.settings.setValue("language", lang)
        self._retranslate_ui()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self, central):
        layout = QVBoxLayout(central)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(15)

        # Header
        header = QHBoxLayout()
        self.title_label = SubtitleLabel("YNCrypt", self)
        header.addWidget(self.title_label)
        header.addStretch(1)
        layout.addLayout(header)

        # Controls
        top = QHBoxLayout()
        top.setSpacing(10)

        self.key_input = LineEdit(self)
        self.key_input.setFixedWidth(300)

        self.rb_enc = RadioButton("", self)
        self.rb_dec = RadioButton("", self)
        self.rb_enc.setChecked(True)

        self.btn_run = PrimaryPushButton("", self)
        self.btn_run.setFixedWidth(140)
        self.btn_run.clicked.connect(self._process)

        top.addWidget(self.key_input)
        top.addWidget(self.rb_enc)
        top.addWidget(self.rb_dec)
        top.addStretch(1)
        top.addWidget(self.btn_run)
        layout.addLayout(top)

        # Text Areas
        text_layout = QHBoxLayout()
        text_layout.setSpacing(15)

        self.lbl_input = CaptionLabel("", self)
        v_in = QVBoxLayout()
        v_in.addWidget(self.lbl_input)
        self.input_box = TextEdit(self)
        v_in.addWidget(self.input_box)

        self.lbl_output = CaptionLabel("", self)
        v_out = QVBoxLayout()
        v_out.addWidget(self.lbl_output)
        self.output_box = TextEdit(self)
        self.output_box.setReadOnly(True)
        v_out.addWidget(self.output_box)

        text_layout.addLayout(v_in)
        text_layout.addLayout(v_out)
        layout.addLayout(text_layout)

    def _retranslate_ui(self):
        self.setWindowTitle(self._t("window_title"))
        self.key_input.setPlaceholderText(self._t("key_ph"))
        self.rb_enc.setText(self._t("encrypt"))
        self.rb_dec.setText(self._t("decrypt"))
        self.btn_run.setText(self._t("run"))
        self.lbl_input.setText(self._t("input_label"))
        self.lbl_output.setText(self._t("output_label"))
        self._build_menubar()

    # ── Logic ─────────────────────────────────────────────────────────────────

    def _load_chars(self):
        try:
            with open("chars.txt", "r", encoding="utf-8") as f:
                cl = [line.replace("\n", "") for line in f]
            if " " not in cl:
                cl.append(" ")
            return cl
        except FileNotFoundError:
            return []

    def _process(self):
        if not self.char_list:
            MessageBox(self._t("err_title"), self._t("err_no_chars"), self).exec()
            return
        kw = self.key_input.text()
        txt = self.input_box.toPlainText()
        mod = "ş" if self.rb_enc.isChecked() else "ç"
        if not kw or not txt:
            return
        try:
            kn = [self.char_list.index(c) for c in kw]
            tn = [self.char_list.index(c) for c in txt]
            l_len = len(self.char_list)
            res = ""
            for i in range(len(txt)):
                sk = kn[i % len(kn)]
                se = tn[i]
                idx = (se + sk) % l_len if mod == "ş" else (se - sk) % l_len
                res += self.char_list[idx]
            self.output_box.setPlainText(res)
        except ValueError as e:
            c = str(e).split("'")[1] if "'" in str(e) else "?"
            MessageBox(self._t("err_title"), self._t("err_char_missing", c=c), self).exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon("yncrypt.ico"))
    window = YNCrypt()
    window.setWindowIcon(QIcon("yncrypt.ico"))
    window.resize(900, 480)
    window.show()
    sys.exit(app.exec_())
