# Verification — Oración de la Hora (standalone app)

Built 2026-12-08. Width changed 560 → 460 px and Basil-hour scrolling
added 2026-12-07 (matching the applet shrink: Mauro called the 560 px
popup "innecesariamente GRANDE"). All checks below were run on this VM
(Debian 12, PyQt6, Xvfb). Nothing was tested on a real Plasma session
— see "Not tested".

## What passed

1. **Texts byte-identical to textos.json** — `tests/verify.py` compares
   `TEXTS` (embedded in `oracion-hora.py`, generated verbatim from
   `~/workspace/your_files/libro-oracion/datos/textos.json`) against the
   source: crisostomo 24 ES + 24 EN and basilio_horas.cierre_hora ES/EN
   are identical. Run: `python3 tests/verify.py` → ALL CHECKS PASSED
   (re-run after the width change).
2. **Hour logic, all 24 hours × ES/EN** — same script: Chrysostom
   numbers (06:00→1 … 05:00→24), Basil flags at 6/9/12/15 only,
   2 blocks at Basil hours / 1 otherwise, headings
   ("SAN BASILIO EL GRANDE · PRIMERA HORA" / "SAINT BASIL THE GREAT ·
   FIRST HOUR", "SAN JUAN CRISÓSTOMO · HORA N" /
   "SAINT JOHN CHRYSOSTOM · HOUR N"), subtitles ("6:00 · Primera Hora",
   "8:00 · Hora 3", …), notification titles, block texts, and
   notification bodies (both prayers at 6:00, one prayer at 8:00).
3. **Width change (560 → 460) + scroll cap, measured and rendered:**
   - At 460 px wide the uncapped Basil-hour windows measured
     1138–1198 px tall (all four Basil hours × ES/EN), i.e. over the
     ~1000 px threshold — so the cap + scroll was implemented:
     `WIN_W = 460`, `MAX_WIN_H = 900`, prayer content in a borderless
     transparent `QScrollArea` inside the inner gold frame; the
     watermark stays fixed behind the scrolling text; scroll resets
     to the top on hour/language change.
   - After the change all Basil hours measure **460×900**; single
     hours stay compact and unscrollable (08:00: 460×312).
   - `shots/08-00-single-es.png` (460×312): header, "8:00 · Hora 3",
     gold heading, red drop cap "S" snug, 3 wrapped lines, Chrysostom
     face clearly visible, double gold frame, near-black background.
     No scrollbar.
   - `shots/06-00-basil-es.png` (460×900, top) and
     `shots/06-00-basil-es-bottom.png` (scrolled to the bottom):
     Basil cierre complete ("…SIGLOS DE LOS SIGLOS. AMÉN."), divider
     with gold line + cross, Chrysostom hour 1 with snug red "S",
     Three Hierarchs watermark (face visible), thin scrollbar on the
     right.
   - `shots/09-00-basil-en.png` (460×900, top) and
     `shots/09-00-basil-en-bottom.png` (bottom): English, "9:00 ·
     Third Hour", "SAINT BASIL THE GREAT · THIRD HOUR", hour 4.
     "COMPASS US ABOUT WITH THY HOLY ANGELS" — **"ABOUT" is whole on
     the line, not clipped** (the earlier clipping bug did not return
     at the new width); prayer ends "…AGES OF AGES. AMEN." complete.
   - Longest headings checked at hour 24 (05:00, ES + EN):
     "SAN JUAN CRISÓSTOMO · HORA 24" and "SAINT JOHN CHRYSOSTOM ·
     HOUR 24" both fit on one line in gold, no overflow (460×372).
   - `shots/12-00-basil-installed.png` (460×900): rendered from the
     INSTALLED copy (after `install.sh` with a test HOME): Sexta,
     Chrysostom hour 7.
4. **Bug found and fixed during verification** — the first EN render
   clipped the final "T" of "ABOUT" (English closing prayer): wrapping
   measured with `QFontMetrics.horizontalAdvance(whole string)` (with
   kerning) while the per-glyph painter is wider. Fixed: `wrap_text`
   now measures as the sum of per-character advances, the same way the
   labels render. Re-rendered and re-checked: "ABOUT" now wraps whole
   to the next line.
5. **Syntax** — `python3 -m py_compile oracion-hora.py` passes.
6. **Tray icon** — `images/cruz-64-white.png` (64×96, the verified
   cross render from the applet project) inspected composited on a
   dark panel colour: short top bar, longest middle bar, footrest
   slanted right-side-up.
7. **Install/uninstall end-to-end** — `install.sh` run with a test
   HOME: files land in `.local/share/oracion-hora/`,
   `.local/bin/oracion-hora` (launcher), `.local/share/applications/`
   (desktop file with substituted paths); the installed copy runs and
   renders (see shot 12:00). `uninstall.sh` removes all three plus a
   possible autostart entry.

## Not tested (honest)

- **Real Plasma session:** no live Plasma desktop in this VM, so the
  system-tray icon appearing, click-to-toggle, close-to-tray, tray
  menu, and hourly `showMessage` notifications are NOT tested here.
  The window, texts, hour logic, gradient and shadow WERE tested
  offscreen (Xvfb) and the screenshots were read.
- Screens shorter than 900 px: Basil-hour windows are capped at
  900 px tall and scroll inside the frame, so they fit any laptop
  screen; the scroll area itself was verified offscreen (scrollbar
  appears, content reaches the bottom), but wheel scrolling was not
  tested on a real Plasma session.

## Known deviations from the mockups

- Drop shadow: black, blurred (radius 2, via QGraphicsBlurEffect),
  offset (1, 3), 85% opacity — as in the mockups (the applet used an
  unblurred offset copy; this app does the real blur).
- The per-letter gradient is the subtle 2-stop version from the
  mockups (not the metallic 5-stop gold of the Libro de Oración app);
  the per-glyph painting technique is reused from that app.

## 4. Windows port (2026-12-08)

Audit of `oracion-hora.py` for Windows, done 2026-12-08:

- **No Linux-only calls in the runtime path.** The only platform
  surface was resource paths: `HERE` came from `__file__`, which does
  not reliably locate the bundled `fonts/` and `images/` folders from
  a PyInstaller onefile exe. Fixed with `_resource_dir()`: frozen
  builds use `sys._MEIPASS`, source runs use the script's directory.
  Everything else (`os.path.join`, `QSettings`, `QSystemTrayIcon`,
  `showMessage`, `QFontDatabase.addApplicationFont`, `argparse`) is
  already cross-platform. File stays UTF-8/LF; Windows Python reads
  LF fine.
- `windows/cruz.ico` (6 sizes, 16–256 px) was drawn from the verified
  cross geometry (SVG viewBox 80x120: short top bar, longest middle
  bar, footrest slanted right-side-up) and visually checked at 256 px.
  The tray/window icon stays the white `cruz-64-white.png`, as
  specified; `.ico` is only the exe file icon (PyInstaller requires
  `.ico` on Windows).
- `windows/run.bat` (ASCII only — cmd.exe garbles UTF-8 accents),
  `windows/build.bat` (one-command PyInstaller onefile/windowed
  build; `pause` skipped when `CI` is set, so CI does not hang),
  `windows/requirements-windows.txt` (PyQt6, pyinstaller),
  `windows/README-WINDOWS.md` (run-from-source and build-exe steps),
  `windows/github-workflow.yml` (copy to `.github/workflows/
  build-windows.yml`; builds on windows-latest, uploads the exe).

Verification after the change:

- `python -m py_compile oracion-hora.py` — clean.
- `tests/verify.py` — ALL CHECKS PASSED (texts byte-identical,
  24 h x ES/EN logic, notification bodies).
- Offscreen re-render, 8:00 single prayer: 460x312, byte-identical
  pixels to the previously verified shot (same SHA-256); face visible,
  drop cap snug, frame present — no regression.
- **No local .exe was built**: Wine is not installed in this VM and
  is not quickly installable (apt lists were empty/stuck); the
  Wine + Windows Python + PyInstaller chain was not attempted.
  The .exe must come from `build.bat` on a Windows PC or from the
  GitHub Actions workflow (needs a repo to push to — none created).

Not tested on real Windows: tray icon appearing, click-to-toggle,
close-to-tray, tray menu, `showMessage` notifications, and the
PyInstaller build itself (all three need a Windows machine).
