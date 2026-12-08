#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Oración de la Hora — standalone desktop app (PyQt6, KDE Plasma 6 / Windows).

Shows ONLY the current hour's prayer(s): one of St. John Chrysostom's
24 hourly prayers, plus St. Basil the Great's closing prayer at the
Hours (6, 9, 12, 15). Lives in the system tray (white Orthodox cross);
click the tray icon to open/close the window. Closing the window hides
it to the tray (it does NOT quit). One notification per hour.

Runs on Linux (python3 + PyQt6) and on Windows — either from source
(pythonw.exe, see windows/run.bat) or as a single OracionHora.exe
built with PyInstaller (see windows/build.bat). No Linux-only calls
in the runtime path; QSettings uses the registry on Windows and
~/.config on Linux, both fine.

Design follows the approved applet mockups exactly: near-black
background, saint watermark fading to black, double gold frame,
Cinzel with per-letter vertical gradient, red drop cap snug against
the text, soft drop shadow on the letters.

Texts are EMBEDDED in this file (generated verbatim from
~/workspace/your_files/libro-oracion/datos/textos.json) — no runtime
file loading, which proved unreliable from a plasmoid.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta

from PyQt6.QtCore import Qt, QTimer, QSettings, QRectF, QPointF
from PyQt6.QtGui import (QColor, QFont, QFontDatabase, QFontMetrics, QIcon,
                         QLinearGradient, QPainter, QPen, QPixmap,
                         QBrush, QAction)
from PyQt6.QtWidgets import (QApplication, QFrame, QMenu, QPushButton,
                             QScrollArea, QSystemTrayIcon, QWidget,
                             QGraphicsBlurEffect, QGraphicsPixmapItem,
                             QGraphicsScene)

def _resource_dir():
    """Directory holding the bundled fonts/ and images/ folders.

    Next to the script when run from source; inside the PyInstaller
    bundle (sys._MEIPASS) when frozen into OracionHora.exe on Windows.
    __file__ alone does NOT work for a onefile exe: it points into the
    temp extraction dir only by accident, and the data folders would
    not be found if the layout ever changed."""
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS",
                        os.path.dirname(os.path.abspath(sys.executable)))
    return os.path.dirname(os.path.abspath(__file__))


HERE = _resource_dir()
FONTS_DIR = os.path.join(HERE, "fonts")
IMAGES_DIR = os.path.join(HERE, "images")

# ---------------------------------------------------------------------------
# Design constants (from the approved PIL mockups)
# ---------------------------------------------------------------------------
BG = QColor(20, 19, 24)            # #141318 casi negro
TEXT_TOP = QColor(247, 248, 249)
TEXT_BOTTOM = QColor(206, 209, 213)
MUTED_TOP = QColor(182, 187, 192)
MUTED_BOTTOM = QColor(150, 155, 160)
GOLD_TOP = QColor(232, 205, 109)
GOLD_BOTTOM = QColor(176, 141, 46)
RED_TOP = QColor(200, 68, 47)
RED_BOTTOM = QColor(150, 40, 28)
GOLD_DIM = QColor(150, 122, 45)    # #967a2d marco exterior
GOLD_DIM2 = QColor(110, 92, 51)    # #6e5c33 marco interior
LINE_COLOR = QColor(74, 79, 85)
TITLE_COLOR = QColor(239, 240, 241)

WIN_W = 460
MAX_WIN_H = 900              # Basil hours scroll inside the frame past this
MARGIN = 28
FRAME_PAD = 16
HEADER_H = 92
CONTENT_X = MARGIN + FRAME_PAD + 6          # 50
CONTENT_W = WIN_W - 2 * MARGIN - 2 * FRAME_PAD   # 372
BOTTOM_GAP = 22                  # background below the frame, as mockups
# Scroll area (inside the inner gold frame) and content offsets.
SCROLL_X = FRAME_PAD + 5                 # 21
SCROLL_W = WIN_W - 2 * FRAME_PAD - 10    # 418
CONTENT_OFF_X = CONTENT_X - SCROLL_X     # 29
TOP_OFF = 19                     # content top inside the scroll area

# ---------------------------------------------------------------------------
# Texts (embedded, generated verbatim from textos.json — see build step)
# ---------------------------------------------------------------------------
TEXTS = {
 "crisostomo": {
  "es": [
   "Señor, no me prives de tus bienes celestiales.",
   "Señor, líbrame de los tormentos eternos.",
   "Señor, si he pecado con la mente o el pensamiento, de palabra o de obra, perdóname.",
   "Señor, líbrame de toda ignorancia y olvido, de la pusilanimidad y de la dureza de corazón.",
   "Señor, líbrame de toda tentación.",
   "Señor, ilumina mi corazón, que el mal deseo ha entenebrecido.",
   "Señor, yo como hombre he pecado; mas Tú, como Dios compasivo, ten piedad de mí, viendo la debilidad de mi alma.",
   "Señor, envía tu gracia en mi ayuda, para que glorifique tu santo nombre.",
   "Señor Jesucristo, inscribe a mí, tu siervo, en el Libro de la Vida, y concédeme un buen fin.",
   "Señor Dios mío, aunque nada bueno haya hecho ante Ti, concédeme sin embargo, por tu gracia, hacer un buen comienzo.",
   "Señor, rocía en mi corazón el rocío de tu gracia.",
   "Señor del cielo y de la tierra, acuérdate de mí, tu siervo pecador, frío de corazón e impuro, en tu Reino. Amén.",
   "Señor, acéptame en penitencia.",
   "Señor, no me abandones.",
   "Señor, no me dejes caer en tentación.",
   "Señor, concédeme buenos pensamientos.",
   "Señor, concédeme lágrimas, memoria de la muerte y compunción.",
   "Señor, concédeme el pensamiento de confesar mis pecados.",
   "Señor, concédeme humildad, castidad y obediencia.",
   "Señor, concédeme paciencia, magnanimidad y mansedumbre.",
   "Señor, planta en mí la raíz de todo bien, el temor de Ti en mi corazón.",
   "Señor, hazme digno de amarte con toda mi alma y mi mente, y de hacer tu voluntad en todo.",
   "Señor, protégeme de los hombres malos, de los demonios, de las pasiones y de toda otra cosa indecorosa.",
   "Señor, Tú sabes lo que haces, como quieres; hágase también tu voluntad en mí, pecador, porque bendito eres por los siglos. Amén."
  ],
  "en": [
   "O Lord, deprive me not of Thy heavenly blessings.",
   "O Lord, deliver me from eternal torment.",
   "O Lord, if I have sinned in mind or thought, in word or deed, forgive me.",
   "O Lord, deliver me from all ignorance and forgetfulness, from faint-heartedness and hardness of heart.",
   "O Lord, deliver me from all temptation.",
   "O Lord, enlighten my heart which evil desire hath darkened.",
   "O Lord, I, as a man, have sinned; but Thou, as the compassionate God, have mercy on me, seeing the infirmity of my soul.",
   "O Lord, send Thy grace to my help, that I may glorify Thy holy name.",
   "O Lord Jesus Christ, write me, Thy servant, in the Book of Life, and grant me a good end.",
   "O Lord my God, even though I have done nothing good in Thy sight, yet grant me by Thy grace to make a good beginning.",
   "O Lord, sprinkle into my heart the dew of Thy grace.",
   "O Lord of heaven and earth, remember me, Thy sinful servant, cold of heart and impure, in Thy kingdom. Amen.",
   "O Lord, accept me in penitence.",
   "O Lord, forsake me not.",
   "O Lord, lead me not into temptation.",
   "O Lord, grant me good thoughts.",
   "O Lord, grant me tears, remembrance of death, and compunction.",
   "O Lord, grant me the thought of confessing my sins.",
   "O Lord, grant me humility, chastity, and obedience.",
   "O Lord, grant me patience, magnanimity, and meekness.",
   "O Lord, plant in me the root of all good, the fear of Thee in my heart.",
   "O Lord, grant me to love Thee with all my soul and mind, and to do Thy will in all things.",
   "O Lord, protect me from evil men, from demons, from passions, and from every other unseemly thing.",
   "O Lord, Thou knowest what Thou doest, as Thou willest; may Thy will be done also in me, a sinner, for blessed art Thou unto the ages. Amen."
  ]
 },
 "basilio_horas": {
  "cierre_hora": {
   "es": "Tú que en todo tiempo y a toda hora, tanto en el cielo como en la tierra, eres adorado y glorificado, Cristo Dios, paciente, grande en misericordia y ternura, que amas al justo y tienes piedad del pecador, que a todos los hombres llamas a la salvación, por la promesa de bienes venideros, tú mismo, Señor, recibe también nuestras súplicas en esta hora; dirige nuestra vida en tus mandamientos, santifica nuestras almas, limpia nuestros cuerpos, dirige nuestros pensamientos, limpia nuestra mente, líbranos de toda tribulación, iniquidad y aflicción, y rodéanos de tus ángeles santos, para que guardados y guiados por sus huestes, seamos dignos de la unidad de la fe, y del entendimiento de tu inaccesible gloria. Porque bendito eres por los siglos de los siglos. Amén.",
   "en": "Thou Who at all times and at every hour, in heaven and on earth, art worshipped and glorified, O Christ God, Who art long-suffering, plenteous in mercy, most compassionate, Who lovest the righteous and hast mercy on sinners, Who callest all to salvation through the promise of good things to come: Receive, O Lord, our prayers at this hour, and guide our life toward Thy commandments. Sanctify our souls, make chaste our bodies, correct our thoughts, purify our intentions, and deliver us from every sorrow, evil, and pain. Compass us about with Thy holy angels, that, guarded and guided by their array, we may attain to the unity of the faith, and the knowledge of Thine unapproachable glory; for blessed art Thou unto the ages of ages. Amen."
  }
 }
}

# ---------------------------------------------------------------------------
# Hour logic (mirrors the applet's horas.js exactly)
# ---------------------------------------------------------------------------
BASIL_HOURS = {6: "first", 9: "third", 12: "sixth", 15: "ninth"}
BASIL_NAMES = {
    "first": {"es": "Primera Hora", "en": "First Hour"},
    "third": {"es": "Tercia", "en": "Third Hour"},
    "sixth": {"es": "Sexta", "en": "Sixth Hour"},
    "ninth": {"es": "Nona", "en": "Ninth Hour"},
}


def chrysostom_number(hour):
    """06:00 -> 1, 07:00 -> 2, ..., 05:00 -> 24."""
    return ((hour - 6) % 24) + 1


def hour_info(dt, lang):
    """Full info for the hour: headings, subtitle, prayer blocks,
    window title and notification title, in `lang` ("es" | "en")."""
    lang = "en" if lang == "en" else "es"
    hour = dt.hour
    num = chrysostom_number(hour)
    basil_key = BASIL_HOURS.get(hour)
    time_label = "%d:%02d" % (hour, dt.minute)
    if lang == "es":
        chrys_heading = "SAN JUAN CRISÓSTOMO · HORA %d" % num
    else:
        chrys_heading = "SAINT JOHN CHRYSOSTOM · HOUR %d" % num
    headings = []
    if basil_key:
        name = BASIL_NAMES[basil_key][lang]
        basil_heading = (
            "SAN BASILIO EL GRANDE · " if lang == "es"
            else "SAINT BASIL THE GREAT · ") + name.upper()
        headings.append({"kind": "basil", "heading": basil_heading})
        subtitle = "%s · %s" % (time_label, name)
    else:
        subtitle = ("%s · Hora %d" % (time_label, num) if lang == "es"
                    else "%s · Hour %d" % (time_label, num))
    headings.append({"kind": "chrysostom", "heading": chrys_heading})
    blocks = []
    for h in headings:
        if h["kind"] == "basil":
            text = TEXTS["basilio_horas"]["cierre_hora"][lang]
        else:
            text = TEXTS["crisostomo"][lang][num - 1]
        blocks.append({"kind": h["kind"], "heading": h["heading"],
                       "text": text})
    title = "Oración de la hora" if lang == "es" else "Prayer of the Hour"
    if basil_key:
        notif_title = BASIL_NAMES[basil_key][lang]
    else:
        notif_title = ("Hora %d" % num if lang == "es"
                       else "Hour %d" % num)
    return {
        "chrysostom_number": num,
        "is_basil": basil_key is not None,
        "basil_key": basil_key,
        "subtitle": subtitle,
        "headings": headings,
        "blocks": blocks,
        "title": title,
        "notification_title": notif_title,
    }


def load_fonts():
    """Load the bundled Cinzel TTFs. Returns the family name to use."""
    for name in ("Cinzel-Regular.ttf", "Cinzel-Bold.ttf"):
        path = os.path.join(FONTS_DIR, name)
        if os.path.exists(path):
            QFontDatabase.addApplicationFont(path)
    return "Cinzel"


def notification_body(info, lang):
    """Text for the hourly notification: both prayers at Basil hours."""
    lang = "en" if lang == "en" else "es"
    chrys = TEXTS["crisostomo"][lang][info["chrysostom_number"] - 1]
    if info["is_basil"]:
        return TEXTS["basilio_horas"]["cierre_hora"][lang] + "\n\n" + chrys
    return chrys


# ---------------------------------------------------------------------------
# Widgets
# ---------------------------------------------------------------------------

class GradientLabel(QWidget):
    """One line of text with a subtle vertical gradient PER LETTER and a
    soft drop shadow (black, blurred, offset (1, 3), 85% opacity),
    matching the approved mockups. Kerning is not applied between
    glyphs (as in the Libro de Oración app's per-letter gold painter);
    at these sizes it is invisible."""

    def __init__(self, text="", family="Cinzel", pixel_size=19, bold=False,
                 top=TEXT_TOP, bottom=TEXT_BOTTOM, letter_spacing=0,
                 shadow=True, align="left", parent=None):
        super().__init__(parent)
        self._text = text
        self._family = family
        self._pixel_size = pixel_size
        self._bold = bold
        self._top = QColor(top)
        self._bottom = QColor(bottom)
        self._spacing = letter_spacing
        self._shadow = shadow
        self._align = align
        self._shadow_pix = None
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._rebuild_font()

    def _rebuild_font(self):
        self._font = QFont(self._family)
        self._font.setPixelSize(self._pixel_size)
        self._font.setBold(self._bold)
        self._fm = QFontMetrics(self._font)
        self._shadow_pix = None
        self._update_size()

    def setText(self, text):
        if text != self._text:
            self._text = text
            self._shadow_pix = None
            self._update_size()
            self.update()

    def setPixelSize(self, size):
        if size != self._pixel_size:
            self._pixel_size = size
            self._rebuild_font()
            self.update()

    def text(self):
        return self._text

    def _advances(self):
        return [self._fm.horizontalAdvance(c) + self._spacing
                for c in self._text]

    def _text_width(self):
        adv = self._advances()
        if not adv:
            return 0
        return sum(adv) - self._spacing  # no trailing spacing

    def _update_size(self):
        self.setFixedSize(max(1, int(self._text_width())),
                          max(1, self._fm.height()))

    def _make_shadow(self):
        """Black copy of the glyphs, blurred (radius 2), for the soft
        drop shadow. Padded so the blur is not clipped."""
        pad = 6
        w, h = self.width(), self.height()
        pix = QPixmap(w + 2 * pad, h + 2 * pad)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        p.setFont(self._font)
        p.setPen(QPen(QColor(0, 0, 0)))
        x = float(pad)
        baseline = pad + self._fm.ascent()
        for ch in self._text:
            adv = self._fm.horizontalAdvance(ch) + self._spacing
            if ch != " ":
                p.drawText(QPointF(x, baseline), ch)
            x += adv
        p.end()
        scene = QGraphicsScene()
        item = QGraphicsPixmapItem(pix)
        eff = QGraphicsBlurEffect()
        eff.setBlurRadius(2.0)
        item.setGraphicsEffect(eff)
        scene.addItem(item)
        out = QPixmap(pix.size())
        out.fill(Qt.GlobalColor.transparent)
        p2 = QPainter(out)
        scene.render(p2, QRectF(out.rect()), QRectF(pix.rect()))
        p2.end()
        return out

    def paintEvent(self, event):
        if not self._text:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        p.setFont(self._font)
        if self._align == "center":
            x0 = (self.width() - self._text_width()) / 2.0
        else:
            x0 = 0.0
        if self._shadow:
            if self._shadow_pix is None:
                self._shadow_pix = self._make_shadow()
            p.setOpacity(0.85)
            # shadow pixmap glyphs sit at (pad, pad); shift so they land
            # at offset (1, 3) from the real glyphs.
            p.drawPixmap(int(x0 + 1 - 6), int(3 - 6), self._shadow_pix)
            p.setOpacity(1.0)
        baseline = self._fm.ascent()
        x = x0
        for ch in self._text:
            adv = self._fm.horizontalAdvance(ch) + self._spacing
            if ch != " ":
                rect = self._fm.tightBoundingRect(ch)
                if rect.isNull():
                    rect = self._fm.boundingRect(ch)
                grad = QLinearGradient(
                    0, baseline + rect.top(), 0,
                    baseline + rect.bottom() + 1)
                grad.setColorAt(0, self._top)
                grad.setColorAt(1, self._bottom)
                p.setPen(QPen(QBrush(grad), 1))
                p.drawText(QPointF(x, baseline), ch)
            x += adv
        p.end()


class CrossWidget(QWidget):
    """Orthodox three-bar cross drawn with QPainter lines (verified
    geometry: short top bar, longest middle bar, footrest slanted with
    the right side up)."""

    def __init__(self, size=34, color=TITLE_COLOR, width=3, parent=None):
        super().__init__(parent)
        self._color = QColor(color)
        self._width = width
        self.setFixedSize(size, size)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):
        w, h = float(self.width()), float(self.height())
        cx = w / 2.0
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(self._color, self._width, Qt.PenStyle.SolidLine,
                      Qt.PenCapStyle.SquareCap))
        p.drawLine(QPointF(cx, 0), QPointF(cx, h))                       # vertical
        p.drawLine(QPointF(cx - w * 0.22, h * 0.16),
                   QPointF(cx + w * 0.22, h * 0.16))                     # top (short)
        p.drawLine(QPointF(cx - w * 0.38, h * 0.38),
                   QPointF(cx + w * 0.38, h * 0.38))                     # middle (longest)
        p.drawLine(QPointF(cx - w * 0.34, h * 0.72),
                   QPointF(cx + w * 0.34, h * 0.60))                     # footrest, right up
        p.end()


class DividerWidget(QWidget):
    """Divider between the two prayers at Basil hours: thin gold line
    with a small cross in the middle (as in the mockups)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(46)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):
        w, h = self.width(), self.height()
        cy = h / 2.0
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(GOLD_DIM, 1))
        p.drawLine(0, int(cy), int(w / 2 - 16), int(cy))
        p.drawLine(int(w / 2 + 16), int(cy), w, int(cy))
        # small cross, 16 px
        s = 16.0
        cx = w / 2.0
        top = cy - s / 2.0
        pen = QPen(GOLD_DIM, 2, Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.SquareCap)
        p.setPen(pen)
        p.drawLine(QPointF(cx, top), QPointF(cx, top + s))
        p.drawLine(QPointF(cx - s * 0.22, top + s * 0.16),
                   QPointF(cx + s * 0.22, top + s * 0.16))
        p.drawLine(QPointF(cx - s * 0.38, top + s * 0.38),
                   QPointF(cx + s * 0.38, top + s * 0.38))
        p.drawLine(QPointF(cx - s * 0.34, top + s * 0.72),
                   QPointF(cx + s * 0.34, top + s * 0.60))
        p.end()


def wrap_text(text, font, widths):
    """Word-wrap `text`; widths(i) gives the max width of line i.
    Returns a list of lines (no trailing spaces).

    Width is measured as the SUM of per-character advances — the same
    way GradientLabel renders (glyph by glyph, no kerning). Measuring
    with QFontMetrics.horizontalAdvance(whole_string) would understate
    the rendered width by the kerning, and the last glyph of a full
    line would be clipped at the block edge (seen 2026-12-08: the "T"
    of "ABOUT" in the English closing prayer)."""
    words = text.split()
    lines, cur, i = [], "", 0
    fm = QFontMetrics(font)

    def width_of(s):
        return sum(fm.horizontalAdvance(c) for c in s)

    for w in words:
        trial = (cur + " " + w).strip()
        if width_of(trial) <= widths(i) or not cur:
            cur = trial
        else:
            lines.append(cur)
            i += 1
            cur = w
    if cur:
        lines.append(cur)
    return lines


class PrayerBlock(QWidget):
    """One prayer: centered gold heading + body with a large red drop
    cap, snug against the text (first two body lines indented by the
    cap width only), as in the mockups."""

    LINE_H = 30
    HEADING_H = 30
    TRAILING = 30

    def __init__(self, heading, text, parent=None):
        super().__init__(parent)
        self._heading = heading
        self._text = text
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._heading_label = GradientLabel(
            heading, family="Cinzel", pixel_size=16, bold=True,
            top=GOLD_TOP, bottom=GOLD_BOTTOM, letter_spacing=2,
            align="center", parent=self)
        self._cap_label = GradientLabel(
            text[0] if text else "", family="Cinzel", pixel_size=54,
            bold=True, top=RED_TOP, bottom=RED_BOTTOM, parent=self)
        self._line_labels = []
        self._lines = []
        self._cap_w = 0

    def layout_block(self):
        w = self.width()
        if w <= 0 or not self._text:
            return
        # Heading: shrink 16 -> 12 px until it fits on one line.
        size = 16
        while size > 12:
            f = QFont("Cinzel")
            f.setPixelSize(size)
            f.setBold(True)
            fm = QFontMetrics(f)
            adv = sum(fm.horizontalAdvance(c) + 2 for c in self._heading)
            if adv <= w:
                break
            size -= 1
        self._heading_label.setPixelSize(size)
        # Center the heading: the label sizes itself to its text, so
        # position it by its own width (setGeometry would be clamped
        # by the label's fixed size).
        self._heading_label.move((w - self._heading_label.width()) // 2, 0)
        # Drop cap width (measured + 4 px gap, as in the mockups).
        cap_font = QFont("Cinzel")
        cap_font.setPixelSize(54)
        cap_font.setBold(True)
        cap_fm = QFontMetrics(cap_font)
        self._cap_w = int(cap_fm.horizontalAdvance(self._text[0])) + 4
        # Wrap the rest: first two lines narrower (cap indent).
        body_font = QFont("Cinzel")
        body_font.setPixelSize(19)
        rest = self._text[1:]
        cw = self._cap_w
        self._lines = wrap_text(
            rest, body_font,
            lambda i: w - cw if i < 2 else w)
        # Position the cap: 6 px above the first body line.
        self._cap_label.setGeometry(0, self.HEADING_H - 6,
                                    self._cap_label.width(),
                                    self._cap_label.height())
        # Line labels (reuse, create or drop as needed).
        while len(self._line_labels) < len(self._lines):
            lab = GradientLabel(family="Cinzel", pixel_size=19,
                                top=TEXT_TOP, bottom=TEXT_BOTTOM,
                                parent=self)
            self._line_labels.append(lab)
        while len(self._line_labels) > len(self._lines):
            lab = self._line_labels.pop()
            lab.deleteLater()
        for i, ln in enumerate(self._lines):
            lab = self._line_labels[i]
            lab.setText(ln)
            lab.setGeometry(self._cap_w if i < 2 else 0,
                            self.HEADING_H + i * self.LINE_H,
                            lab.width(), lab.height())
            lab.show()
        h = (self.HEADING_H + len(self._lines) * self.LINE_H
             + self.TRAILING)
        self.setFixedHeight(h)
        if self.height() != h:
            # No layout manager resizes us: do it explicitly (the
            # resizeEvent this triggers re-runs layout_block, which
            # then converges — Qt skips resize events when the size
            # does not change).
            self.resize(self.width(), h)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.layout_block()


# ---------------------------------------------------------------------------
# Main window
# ---------------------------------------------------------------------------

class PrayerWindow(QWidget):
    def __init__(self, test_time=None, lang=None, parent=None):
        super().__init__(parent)
        self._test_time = test_time  # datetime.time or None (testing only)
        self._settings = QSettings("OracionHora", "Oracion de la Hora")
        self._lang = (lang or self._settings.value("language", "es")
                      or "es")
        if self._lang not in ("es", "en"):
            self._lang = "es"
        self._info = None
        self._signature = None
        self._blocks = []
        self._wm_key = None
        self._wm_pix = None
        self._tray = None

        self.setWindowTitle("Oración de la Hora")
        self.setWindowIcon(QIcon(os.path.join(
            IMAGES_DIR, "cruz-64-white.png")))
        self.setFixedWidth(WIN_W)

        # Header children (absolute positions, as in the mockups).
        self._cross = CrossWidget(34, color=TITLE_COLOR, width=3, parent=self)
        self._title = GradientLabel(family="Cinzel", pixel_size=24,
                                    bold=True, top=TEXT_TOP,
                                    bottom=TEXT_BOTTOM, parent=self)
        self._subtitle = GradientLabel(family="Cinzel", pixel_size=15,
                                       top=MUTED_TOP, bottom=MUTED_BOTTOM,
                                       parent=self)
        self._lang_btn = QPushButton("ES", self)
        self._lang_btn.setFlat(True)
        self._lang_btn.setFont(self._subtitle_font())
        self._lang_btn.setStyleSheet(
            "QPushButton { color: #a8adb2; border: none; padding: 0; }"
            "QPushButton:hover { color: #e8cd6d; }")
        self._lang_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._lang_btn.clicked.connect(self._toggle_lang)

        # Scrollable content: the prayer blocks live in a content
        # widget inside a borderless, transparent scroll area that
        # sits inside the inner gold frame. When the content fits
        # (single-prayer hours) no scrollbar appears and the window
        # stays compact; at Basil hours the window is capped at
        # MAX_WIN_H and the content scrolls (like the applet's
        # Flickable), so it fits a laptop screen.
        self._content = QWidget(self)
        self._content.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground)
        self._scroll = QScrollArea(self)
        self._scroll.setWidget(self._content)
        self._scroll.setWidgetResizable(False)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QScrollBar:vertical { background: transparent; width: 10px;"
            " margin: 0; }"
            "QScrollBar::handle:vertical { background: #4a4f55;"
            " border-radius: 5px; min-height: 30px; }"
            "QScrollBar::add-line:vertical,"
            " QScrollBar::sub-line:vertical { height: 0; }"
            "QScrollBar::add-page:vertical,"
            " QScrollBar::sub-page:vertical { background: transparent; }")
        self._scroll.viewport().setStyleSheet("background: transparent;")

        self._divider = DividerWidget(self._content)
        self._divider.hide()

        self.refresh()

    def _subtitle_font(self):
        f = QFont("Cinzel")
        f.setPixelSize(15)
        f.setBold(True)
        return f

    def setTray(self, tray):
        self._tray = tray

    def _now(self):
        if self._test_time is not None:
            return datetime.combine(datetime.now().date(), self._test_time)
        return datetime.now()

    def _toggle_lang(self):
        self._lang = "en" if self._lang == "es" else "es"
        self._settings.setValue("language", self._lang)
        self.refresh()

    def refresh(self):
        info = hour_info(self._now(), self._lang)
        self._info = info
        self._title.setText(info["title"])
        self._subtitle.setText(info["subtitle"])
        self._lang_btn.setText("ES" if self._lang == "es" else "EN")
        sig = [(b["kind"], b["heading"], b["text"])
               for b in info["blocks"]]
        changed = sig != self._signature
        if changed:
            self._signature = sig
            for b in self._blocks:
                b.hide()
                b.deleteLater()
            self._blocks = []
            for b in info["blocks"]:
                self._blocks.append(
                    PrayerBlock(b["heading"], b["text"],
                                parent=self._content))
        self._relayout()
        if changed:
            # New content (new hour / language): back to the top.
            self._scroll.verticalScrollBar().setValue(0)
        self.update()

    def _relayout(self):
        # Header.
        self._cross.move(MARGIN, 26)
        self._title.move(MARGIN + 38, 22)
        self._subtitle.move(MARGIN + 38, 56)
        self._lang_btn.setGeometry(WIN_W - MARGIN - 44, 24, 44, 28)
        # Prayer blocks inside the scrollable content widget.
        y = TOP_OFF
        for i, blk in enumerate(self._blocks):
            if i > 0:
                self._divider.setGeometry(CONTENT_OFF_X, y, CONTENT_W, 46)
                self._divider.show()
                y += 46
            else:
                self._divider.hide()
            blk.setGeometry(CONTENT_OFF_X, y, CONTENT_W, 100)
            blk.layout_block()
            blk.show()
            y += blk.height()
        content_h = y - TOP_OFF
        # Window height: natural when the content fits (single-prayer
        # hours stay compact and unscrollable), capped at MAX_WIN_H
        # at Basil hours — the content then scrolls inside the frame.
        win_h = min(MAX_WIN_H,
                    HEADER_H + content_h + 48 + BOTTOM_GAP)
        self.setFixedSize(WIN_W, win_h)
        frame_h = win_h - HEADER_H - BOTTOM_GAP
        self._scroll.setGeometry(SCROLL_X, HEADER_H + 5,
                                 SCROLL_W, frame_h - 10)
        self._content.setFixedSize(SCROLL_W, TOP_OFF + content_h + TOP_OFF)
        self._wm_key = None  # size changed: recompute watermark

    def _watermark(self):
        kind = "basil" if (self._info and self._info["is_basil"]) \
            else "chrysostom"
        key = (kind, self.width(), self.height())
        if key == self._wm_key:
            return self._wm_pix
        W, H = self.width(), self.height()
        if kind == "chrysostom":
            src = QPixmap(os.path.join(IMAGES_DIR, "crisostomo-solo.jpg"))
            sw, sh = 900, int(src.height() * 900 / src.width())
            if sh < H:  # cover height instead; keep the face centred
                sh = H
                sw = int(src.width() * H / src.height())
                scaled = src.scaled(sw, sh,
                                    Qt.AspectRatioMode.IgnoreAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation)
                fx = int(450 * sw / 900)  # face x in the 900-wide scale
                x0 = max(0, min(fx - W // 2, sw - W))
                crop = scaled.copy(x0, 0, W, H)
            else:
                scaled = src.scaled(sw, sh,
                                    Qt.AspectRatioMode.IgnoreAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation)
                crop = scaled.copy(170, 0, W, H)
            blend = 0.62
        else:
            src = QPixmap(os.path.join(IMAGES_DIR,
                                       "tres-jerarcas-recortado.jpg"))
            sw = W
            sh = int(src.height() * W / src.width())
            if sh < H:
                sh = H
                sw = int(src.width() * H / src.height())
                scaled = src.scaled(sw, sh,
                                    Qt.AspectRatioMode.IgnoreAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation)
                crop = scaled.copy((sw - W) // 2, 0, W, H)
            else:
                scaled = src.scaled(sw, sh,
                                    Qt.AspectRatioMode.IgnoreAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation)
                top_crop = int((sh - H) * 0.30)
                crop = scaled.copy(0, top_crop, W, H)
            blend = 0.80
        out = QPixmap(W, H)
        out.fill(BG)
        p = QPainter(out)
        p.drawPixmap(0, 0, crop)
        p.fillRect(0, 0, W, H, QColor(20, 19, 24, int(255 * blend)))
        # Soft fade to black at the top and bottom (60 px), as mockups.
        g1 = QLinearGradient(0, 0, 0, 60)
        g1.setColorAt(0, BG)
        g1.setColorAt(1, QColor(20, 19, 24, 0))
        p.fillRect(0, 0, W, 60, g1)
        g2 = QLinearGradient(0, H - 60, 0, H)
        g2.setColorAt(0, QColor(20, 19, 24, 0))
        g2.setColorAt(1, BG)
        p.fillRect(0, H - 60, W, 60, g2)
        p.end()
        self._wm_key = key
        self._wm_pix = out
        return out

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), BG)
        wm = self._watermark()
        if wm is not None and not wm.isNull():
            p.drawPixmap(0, 0, wm)
        frame_h = self.height() - HEADER_H - BOTTOM_GAP
        p.setPen(QPen(GOLD_DIM, 2))
        p.drawRect(FRAME_PAD, HEADER_H, WIN_W - 2 * FRAME_PAD, frame_h)
        p.setPen(QPen(GOLD_DIM2, 1))
        p.drawRect(FRAME_PAD + 5, HEADER_H + 5,
                   WIN_W - 2 * FRAME_PAD - 10, frame_h - 10)
        p.end()

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()

    def closeEvent(self, event):
        if self._tray is not None and self._tray.isVisible():
            self.hide()
            event.ignore()
        else:
            event.accept()


# ---------------------------------------------------------------------------
# Tray + application
# ---------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Oración de la Hora — the prayer of the current hour.")
    ap.add_argument("--time", metavar="HH:MM",
                    help="show this hour instead of the real one (testing)")
    ap.add_argument("--screenshot", metavar="PATH",
                    help="save a screenshot of the window and exit (testing)")
    ap.add_argument("--tray", action="store_true",
                    help="start hidden in the system tray")
    ap.add_argument("--lang", choices=["es", "en"],
                    help="start in Spanish or English")
    args = ap.parse_args(argv)

    from datetime import time as dtime
    test_time = None
    if args.time:
        hh, mm = args.time.split(":")
        test_time = dtime(int(hh), int(mm))

    app = QApplication(sys.argv[:1])
    app.setApplicationName("Oración de la Hora")
    app.setOrganizationName("OracionHora")
    load_fonts()

    window = PrayerWindow(test_time=test_time, lang=args.lang)

    tray = None
    if QSystemTrayIcon.isSystemTrayAvailable():
        app.setQuitOnLastWindowClosed(False)
        tray = QSystemTrayIcon(
            QIcon(os.path.join(IMAGES_DIR, "cruz-64-white.png")), app)
        tray.setToolTip("Oración de la Hora")
        menu = QMenu()
        act_toggle = QAction("Ocultar", menu)
        act_quit = QAction("Salir", menu)
        menu.addAction(act_toggle)
        menu.addSeparator()
        menu.addAction(act_quit)
        tray.setContextMenu(menu)

        def toggle_window():
            if window.isVisible():
                window.hide()
                act_toggle.setText("Mostrar")
            else:
                window.show()
                window.raise_()
                window.activateWindow()
                act_toggle.setText("Ocultar")

        def on_activated(reason):
            if reason == QSystemTrayIcon.ActivationReason.Trigger:
                toggle_window()

        act_toggle.triggered.connect(toggle_window)
        act_quit.triggered.connect(app.quit)
        tray.activated.connect(on_activated)
        tray.show()
        window.setTray(tray)

    # Refresh every 30 s so the window follows the hour.
    refresh_timer = QTimer()
    refresh_timer.setInterval(30000)
    refresh_timer.timeout.connect(window.refresh)
    refresh_timer.start()

    # Hourly notification: one shot to the top of the next hour.
    hour_timer = QTimer()
    hour_timer.setSingleShot(True)

    def schedule_next_hour():
        now = datetime.now()
        nxt = (now + timedelta(hours=1)).replace(minute=0, second=0,
                                                 microsecond=0)
        ms = max(1000, int((nxt - now).total_seconds() * 1000))
        hour_timer.start(ms)

    def on_hour():
        info = hour_info(datetime.now(), window._lang)
        if tray is not None:
            tray.showMessage(
                "Oración de la hora · " + info["notification_title"],
                notification_body(info, window._lang),
                QSystemTrayIcon.MessageIcon.Information, 15000)
        schedule_next_hour()
        window.refresh()

    hour_timer.timeout.connect(on_hour)
    schedule_next_hour()

    if args.screenshot:
        window.show()

        def shot():
            app.processEvents()
            pix = window.grab()
            pix.save(args.screenshot)
            print("screenshot: %s %sx%s"
                  % (args.screenshot, pix.width(), pix.height()))
            app.quit()

        QTimer.singleShot(800, shot)
    elif args.tray:
        window.hide()
    else:
        window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
