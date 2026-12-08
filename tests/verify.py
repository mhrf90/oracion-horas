#!/usr/bin/env python3
"""Verification for oracion-hora.py (no GUI needed):
1. TEXTS byte-identical to textos.json (values compared exactly).
2. Hour logic for all 24 hours x ES/EN: Chrysostom numbers, Basil
   flags, headings, subtitles, notification titles, block texts.
Run: python3 tests/verify.py
"""
import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import importlib.util
_spec = importlib.util.spec_from_file_location(
    "oracion_hora", os.path.join(os.path.dirname(HERE), "oracion-hora.py"))
app = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(app)

failures = []


def check(cond, msg):
    if cond:
        print("  ok:", msg)
    else:
        print("  FAIL:", msg)
        failures.append(msg)


print("== 1. TEXTS vs textos.json ==")
src = json.load(open(os.path.expanduser(
    "~/workspace/your_files/libro-oracion/datos/textos.json")))
check(app.TEXTS["crisostomo"] == src["crisostomo"],
      "crisostomo es/en identical (24+24)")
check(app.TEXTS["basilio_horas"]["cierre_hora"]
      == src["basilio_horas"]["cierre_hora"],
      "basilio cierre_hora es/en identical")

print("== 2. Hour logic, 24 hours x es/en ==")
BASIL = {6: "Primera Hora", 9: "Tercia", 12: "Sexta", 15: "Nona"}
BASIL_EN = {6: "First Hour", 9: "Third Hour", 12: "Sixth Hour",
            15: "Ninth Hour"}
for hour in range(24):
    for lang in ("es", "en"):
        dt = datetime(2026, 12, 7, hour, 0)
        info = app.hour_info(dt, lang)
        num = ((hour - 6) % 24) + 1
        tag = "%02d:00 %s" % (hour, lang)
        check(info["chrysostom_number"] == num,
              "%s chrysostom number %d" % (tag, num))
        check(info["is_basil"] == (hour in BASIL),
              "%s is_basil %s" % (tag, info["is_basil"]))
        check(len(info["blocks"]) == (2 if hour in BASIL else 1),
              "%s %d block(s)" % (tag, len(info["blocks"])))
        if hour in BASIL:
            b0 = info["blocks"][0]
            name = BASIL[hour] if lang == "es" else BASIL_EN[hour]
            exp_head = (("SAN BASILIO EL GRANDE · " if lang == "es"
                         else "SAINT BASIL THE GREAT · ")
                        + name.upper())
            check(b0["kind"] == "basil" and b0["heading"] == exp_head,
                  "%s basil heading %r" % (tag, exp_head))
            check(b0["text"]
                  == src["basilio_horas"]["cierre_hora"][lang],
                  "%s basil text is the cierre" % tag)
            check(info["subtitle"] == "%d:00 · %s" % (hour, name),
                  "%s basil subtitle" % tag)
            check(info["notification_title"] == name,
                  "%s basil notification title" % tag)
        b1 = info["blocks"][-1]
        exp_ch = (("SAN JUAN CRISÓSTOMO · HORA %d" % num) if lang == "es"
                  else ("SAINT JOHN CHRYSOSTOM · HOUR %d" % num))
        check(b1["kind"] == "chrysostom" and b1["heading"] == exp_ch,
              "%s chrysostom heading" % tag)
        check(b1["text"] == src["crisostomo"][lang][num - 1],
              "%s chrysostom text #%d" % (tag, num))
        if hour not in BASIL:
            exp_sub = ("%d:00 · Hora %d" % (hour, num) if lang == "es"
                       else "%d:00 · Hour %d" % (hour, num))
            check(info["subtitle"] == exp_sub, "%s subtitle" % tag)
            exp_nt = ("Hora %d" % num if lang == "es"
                      else "Hour %d" % num)
            check(info["notification_title"] == exp_nt,
                  "%s notification title" % tag)
        check(info["title"] == ("Oración de la hora" if lang == "es"
                                else "Prayer of the Hour"),
              "%s window title" % tag)

print("== 3. Notification body ==")
info = app.hour_info(datetime(2026, 12, 7, 6, 0), "es")
body = app.notification_body(info, "es")
check(body.startswith(src["basilio_horas"]["cierre_hora"]["es"])
      and "\n\n" in body
      and body.endswith(src["crisostomo"]["es"][0]),
      "6:00 notification carries BOTH prayers")
info = app.hour_info(datetime(2026, 12, 7, 8, 0), "es")
check(app.notification_body(info, "es") == src["crisostomo"]["es"][2],
      "8:00 notification carries one prayer")

print()
if failures:
    print("FAILURES: %d" % len(failures))
    sys.exit(1)
print("ALL CHECKS PASSED")
