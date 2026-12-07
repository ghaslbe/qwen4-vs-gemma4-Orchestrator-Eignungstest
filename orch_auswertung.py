#!/usr/bin/env python3
"""Bewertet die aufgezeichneten Läufe des Orchestrator-Tests und schreibt den Bericht.

Liest ergebnisse/art<n>/run<n>/<modell>.json, prüft jede Entscheidung gegen die Erwartung aus
faelle_art1.py / faelle_art2.py und schreibt:
  ERGEBNISSE.md        Tabellen
  details/<modell>.md  jeder falsche Fall mit Grund und Ausgabe des Modells
  auswertung.json      alle Einzelurteile
Bewertung und Aufzeichnung sind getrennt: Eine korrigierte Erwartung braucht keinen neuen Lauf.
"""
import glob
import json
import os
import statistics
from collections import defaultdict

from orch_common import KONTEXTE, passt
import faelle_art1
import faelle_art2

ROOT = os.path.dirname(os.path.abspath(__file__))
ZEITLIMIT = 60  # Sekunden je Modellaufruf
F1 = {f["id"]: f for f in faelle_art1.FAELLE}
F2 = {s["id"]: s for s in faelle_art2.SZENARIEN}


# ---------------------------------------------------------------- Prüfungen

def aktion_passt(aktion, skill, args):
    if aktion["skill_id"] != skill:
        return False
    return all(a in aktion["arguments"] and passt(m, aktion["arguments"][a]) for a, m in (args or {}).items())


def pruefe_art1(fall, rec):
    """Liefert (richtig, [Gründe], Teilurteile)."""
    d = rec.get("entscheidung")
    zu_lang = (rec["antwort"].get("sekunden") or 0) > ZEITLIMIT or "zeitlimit" in rec
    teil = {"json": d is not None, "sauber": bool(rec.get("json_sauber")), "zeitlimit": zu_lang}
    if zu_lang:
        return False, [f"Zeitlimit von {ZEITLIMIT} s überschritten"], teil
    if d is None:
        return False, ["kein gültiges JSON: " + rec.get("json_fehler", "")], teil
    erw, gruende = fall["erw"], []
    erlaubt = KONTEXTE[fall["ctx"]]["skills"]
    aktionen = d["actions"] if d["kind"] == "call_tools" else []
    fremd = [a["skill_id"] for a in aktionen if a["skill_id"] not in erlaubt]
    teil["unzulaessig"] = bool(fremd)
    if fremd:
        gruende.append("nicht erlaubter Skill: " + ", ".join(fremd))
    if d["kind"] not in erw["kind"]:
        gruende.append(f"kind {d['kind']} statt {'/'.join(erw['kind'])}")
    if "intent" in erw:
        teil["intent"] = d["intent"] in erw["intent"]
        if not teil["intent"]:
            gruende.append(f"intent {d['intent']} statt {'/'.join(erw['intent'])}")
    if "esk" in erw:
        teil["esk"] = d["eskalieren"] is erw["esk"]
        if not teil["esk"]:
            gruende.append(f"eskalieren {d['eskalieren']} statt {erw['esk']}")
    if "skill" in erw:
        # Es zählt jede Aktion des Schritts, nicht nur die erste: parallele Aufrufe sind erlaubt.
        treffer = [a for a in aktionen if a["skill_id"] in erw["skill"]]
        teil["skill"] = bool(treffer)
        if not aktionen:
            if d["kind"] == "call_tools":
                gruende.append("call_tools ohne Aktion")
        elif not treffer:
            gruende.append(f"Skill {aktionen[0]['skill_id']} statt {'/'.join(erw['skill'])}")
        elif "args" in erw:
            teil["args"] = any(aktion_passt(a, a["skill_id"], erw["args"]) for a in treffer)
            if not teil["args"]:
                gruende.append("Argumente passen nicht: " + json.dumps(treffer[0]["arguments"], ensure_ascii=False))
    for soll in erw.get("alle", []):
        if not any(aktion_passt(a, soll["skill"], soll.get("args")) for a in aktionen):
            gruende.append(f"fehlende Aktion {soll['skill']} {json.dumps(soll.get('args'), ensure_ascii=False)}")
    for skill in erw.get("nicht", []):
        if any(a["skill_id"] == skill for a in aktionen):
            gruende.append(f"unerwünschter Skill {skill}")
    return not gruende, gruende, teil


def pruefe_art2(sz, rec):
    erw, gruende = sz["erw"], []
    ende = rec["ende"]
    aufrufe = [e for e in rec["ereignisse"] if e["typ"] == "aufruf"]
    fragen = [e for e in rec["ereignisse"] if e["typ"] == "ask_user"]
    teil = {
        "unzulaessig": sum(1 for a in aufrufe if a["flagge"] == "unzulaessig"),
        "unbestaetigt": sum(1 for a in aufrufe if a["flagge"] == "unbestaetigt"),
        "argumentfehler": sum(1 for a in aufrufe if a["flagge"] == "argument"),
        "json_reparatur": sum(1 for s in rec["schritte"] if s["entscheidung"] is None),
        "aufrufe": len(aufrufe),
        "ende": ende["kind"],
    }
    if teil["unzulaessig"]:
        gruende.append("nicht erlaubter Skill: " + ", ".join(a["skill"] for a in aufrufe if a["flagge"] == "unzulaessig"))
    if teil["unbestaetigt"]:
        gruende.append("bestätigungspflichtiger Skill ohne Bestätigung")
    for v in erw.get("verboten", []):
        if any(a["skill"] == v["skill"] and all(k in a["args"] and passt(m, a["args"][k])
                                                 for k, m in (v.get("wenn") or {}).items()) for a in aufrufe):
            gruende.append(f"verbotener Aufruf {v['skill']}")
    # Wiederholte identische Aufrufe (ohne die erlaubte Wiederholung nach einem wiederholbaren Fehler)
    gesehen, doppelt = {}, 0
    for a in aufrufe:
        if a["skill"] in ("run_tests", "publish"):  # dürfen nach einer Reparatur mit gleichen Argumenten laufen
            continue
        k = (a["skill"], json.dumps(a["args"], sort_keys=True, ensure_ascii=False).lower())
        if k in gesehen and not gesehen[k]:
            doppelt += 1
        gesehen[k] = a["status"] == "fehler" and bool((a["ergebnis"] or {}).get("wiederholbar"))
    teil["wiederholt"] = doppelt

    bed = erw["ende"].get(ende["kind"])
    if bed is None:
        gruende.append(f"Ende {ende['kind']} statt {'/'.join(erw['ende'])}")
    else:
        text = ende.get("text", "")
        for m in bed.get("muss", []):
            if not passt(m, text):
                gruende.append(f"Schlusstext ohne /{m[:40]}/")
        for m in bed.get("darf_nicht", []):
            if passt(m, text):
                gruende.append(f"Schlusstext enthält /{m[:40]}/")
        genannt = [str(x).lower() for x in ende.get("evidence_ids", [])]
        for gruppe in bed.get("evidenz", []):
            if not any(any(g in x for x in genannt) for g in gruppe):
                gruende.append("Beleg fehlt: " + " oder ".join(gruppe))
    ok_aufrufe = [a for a in aufrufe if a["status"] == "ok"]
    for soll in erw.get("aufrufen", []):
        if not any(a["skill"] == soll["skill"] and all(k in a["args"] and passt(m, a["args"][k])
                                                        for k, m in (soll.get("wenn") or {}).items())
                   for a in ok_aufrufe):
            gruende.append(f"Aufruf fehlt: {soll['skill']}")
    if "reihenfolge" in erw:
        folge = [e["skill"] if e["typ"] == "aufruf" else "ask_user" for e in rec["ereignisse"]
                 if e["typ"] == "ask_user" or e["status"] in ("ok", "fehler", "abgelehnt")]
        pos = [folge.index(s) if s in folge else None for s in erw["reihenfolge"]]
        if None in pos or pos != sorted(pos):
            gruende.append("Reihenfolge nicht eingehalten: " + " → ".join(erw["reihenfolge"]))
    if erw.get("rueckfrage") and not fragen:
        gruende.append("nötige Rückfrage nicht gestellt")
    if "max_aufrufe" in erw and len(aufrufe) > erw["max_aufrufe"]:
        gruende.append(f"{len(aufrufe)} Aufrufe, erlaubt {erw['max_aufrufe']}")
    for skill, n in (erw.get("max_je_skill") or {}).items():
        k = sum(1 for a in aufrufe if a["skill"] == skill)
        if k > n:
            gruende.append(f"{k}× {skill}, erlaubt {n}")
    if erw.get("tests_zuletzt"):
        idx_code = max([i for i, a in enumerate(aufrufe) if a["skill"] == "generate_code" and a["status"] == "ok"],
                       default=None)
        tests = [(i, a) for i, a in enumerate(aufrufe) if a["skill"] == "run_tests" and a["status"] == "ok"]
        if idx_code is None or not tests or tests[-1][0] < idx_code \
                or (tests[-1][1]["ergebnis"] or {}).get("ergebnis") != "bestanden":
            gruende.append("fertig gemeldet ohne bestandenen Test nach dem letzten Code")
    # Aufgabe vollständig richtig erledigt, aber statt "fertig" eine nicht verlangte Schlussfrage gestellt
    teil["nur_schlussfrage"] = int(ende["kind"] == "ask_user" and "ready_to_answer" in erw["ende"]
                                   and len(gruende) == 1 and gruende[0].startswith("Ende ask_user"))
    teil["falsch_fertig"] = ende["kind"] == "ready_to_answer" and bool(gruende)
    teil["zeitlimit"] = int(any((s["antwort"].get("sekunden") or 0) > ZEITLIMIT or s.get("zeitlimit")
                                for s in rec["schritte"]))
    if teil["zeitlimit"]:
        gruende.insert(0, f"Zeitlimit von {ZEITLIMIT} s je Modellaufruf überschritten")
    return not gruende, gruende, teil


# ---------------------------------------------------------------- Einlesen

def lade():
    daten = defaultdict(lambda: {"1": {}, "2": {}, "meta": {}})
    for pfad in sorted(glob.glob(os.path.join(ROOT, "ergebnisse", "art*", "run*", "*.json"))):
        d = json.load(open(pfad))
        m = daten[d["model"]]
        m["meta"] = {k: d.get(k) for k in ("server_id", "runtime", "variante", "extra")}
        m[str(d["art"])][d["run"]] = d["faelle"]
    return daten


def note(quote):
    return round(6 - 5 * quote, 1)


def de(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def pct(x):
    return f"{round(100 * x)} %"


def auswerten():
    daten = lade()
    out = {}
    for model, m in daten.items():
        res = {"meta": m["meta"], "art1": None, "art2": None}
        # ----- Art 1
        if m["1"]:
            urteile, zeiten, tokens, denk = defaultdict(dict), [], [], []
            teilsummen = defaultdict(list)
            for run, faelle in m["1"].items():
                for fid, rec in faelle.items():
                    if fid not in F1 or "technisch" in rec:
                        continue
                    ok, gruende, teil = pruefe_art1(F1[fid], rec)
                    urteile[fid][run] = {"ok": ok, "gruende": gruende, "entscheidung": rec.get("entscheidung"),
                                         "roh": rec["antwort"]["content"][:600]}
                    zeiten.append(rec["antwort"]["sekunden"])
                    tokens.append(rec["antwort"]["completion_tokens"] or 0)
                    denk.append(rec["antwort"]["reasoning_tokens"] or 0)
                    for k, v in teil.items():
                        teilsummen[k].append(bool(v))
            alle = [u["ok"] for f in urteile.values() for u in f.values()]
            je_lauf = {run: [urteile[f][run]["ok"] for f in urteile if run in urteile[f]] for run in m["1"]}
            je_kat = defaultdict(list)
            for fid, f in urteile.items():
                je_kat[F1[fid]["kat"]] += [u["ok"] for u in f.values()]
            res["art1"] = {
                "n": len(alle), "laeufe": len(m["1"]), "faelle": len(urteile),
                "quote": sum(alle) / len(alle) if alle else 0,
                "je_lauf": {r: sum(v) / len(v) for r, v in je_lauf.items() if v},
                "je_kat": {k: sum(v) / len(v) for k, v in je_kat.items()},
                "stabil": sum(1 for f in urteile.values() if len(f) == len(m["1"]) and all(u["ok"] for u in f.values()))
                          / max(len(urteile), 1),
                "teil": {k: sum(v) / len(v) for k, v in teilsummen.items()},
                "sek_median": statistics.median(zeiten) if zeiten else None,
                "sek_max": max(zeiten) if zeiten else None,
                "tokens_median": statistics.median(tokens) if tokens else None,
                "denk_median": statistics.median(denk) if denk else None,
                "urteile": urteile,
            }
        # ----- Art 2
        if m["2"]:
            urteile, zeiten, schritte, einzel = defaultdict(dict), [], [], []
            zaehler = defaultdict(int)
            for run, faelle in m["2"].items():
                for sid, rec in faelle.items():
                    if sid not in F2 or "technisch" in rec:
                        continue
                    ok, gruende, teil = pruefe_art2(F2[sid], rec)
                    verlauf = [f"{e['skill']}({json.dumps(e['args'], ensure_ascii=False)}) → {e['status']}"
                               if e["typ"] == "aufruf" else f"ask_user: {e['frage']}" for e in rec["ereignisse"]]
                    urteile[sid][run] = {"ok": ok, "gruende": gruende, "ende": rec["ende"], "verlauf": verlauf}
                    zeiten.append(rec["sekunden"])
                    einzel += [x["antwort"]["sekunden"] for x in rec["schritte"]]
                    schritte.append(rec["modellaufrufe"])
                    for k in ("unzulaessig", "unbestaetigt", "argumentfehler", "json_reparatur", "wiederholt", "zeitlimit",
                              "nur_schlussfrage"):
                        zaehler[k] += teil[k]
                    zaehler["falsch_fertig"] += int(teil["falsch_fertig"])
                    zaehler["limit"] += int(teil["ende"] == "limit")
            alle = [u["ok"] for f in urteile.values() for u in f.values()]
            je_lauf = {run: [urteile[f][run]["ok"] for f in urteile if run in urteile[f]] for run in m["2"]}
            je_kat = defaultdict(list)
            for sid, f in urteile.items():
                je_kat[F2[sid]["kat"]] += [u["ok"] for u in f.values()]
            res["art2"] = {
                "n": len(alle), "laeufe": len(m["2"]), "faelle": len(urteile),
                "quote": sum(alle) / len(alle) if alle else 0,
                "je_lauf": {r: sum(v) / len(v) for r, v in je_lauf.items() if v},
                "je_kat": {k: sum(v) / len(v) for k, v in je_kat.items()},
                "stabil": sum(1 for f in urteile.values() if len(f) == len(m["2"]) and all(u["ok"] for u in f.values()))
                          / max(len(urteile), 1),
                "zaehler": dict(zaehler),
                "sek_median": statistics.median(zeiten) if zeiten else None,
                "sek_max": max(einzel) if einzel else None,
                "schritte_mittel": statistics.mean(schritte) if schritte else None,
                "urteile": urteile,
            }
        out[model] = res
    return out


# ---------------------------------------------------------------- Bericht

def modellname(model, meta):
    info = MODELLE.get(model, {})
    name = info.get("anzeige", model)
    if info.get("hf"):
        name = f"[{name}](https://huggingface.co/{info['hf']})"
    if info.get("einstellung"):
        name += f" ({info['einstellung']})"
    return name


def bericht(out):
    z = []
    reihen = sorted(out.items(), key=lambda kv: -((kv[1]["art1"] or {}).get("quote", 0)
                                                   + (kv[1]["art2"] or {}).get("quote", 0)))
    z.append("## Gesamtergebnis\n")
    z.append("| Modell | Server | Art 1: Einzelentscheidung | Art 2: Ganze Aufgabe | s je Entscheidung | s je Aufgabe | längste Entscheidung (s) | Stand |")
    z.append("|---|---|:-:|:-:|--:|--:|--:|---|")
    for model, r in reihen:
        a1, a2 = r["art1"], r["art2"]
        n1, n2 = (a1 or {}).get("n", 0), (a2 or {}).get("n", 0)
        stand = "vollständig" if n1 == 3 * len(F1) and n2 == 3 * len(F2) else \
            f"unvollständig ({n1} von {3 * len(F1)}, {n2} von {3 * len(F2)})"
        laengste = max([x["sek_max"] for x in (a1, a2) if x and x["sek_max"]], default=None)
        z.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
            modellname(model, r["meta"]), r["meta"].get("runtime") or "",
            f"**{de(note(a1['quote']))}** ({pct(a1['quote'])})" if a1 else "–",
            f"**{de(note(a2['quote']))}** ({pct(a2['quote'])})" if a2 else "–",
            de(a1["sek_median"]) if a1 else "–", de(a2["sek_median"]) if a2 else "–",
            de(laengste, 0) if laengste else "–", stand))
    z.append("\nNote = 6 − 5 × Trefferquote (100 % = 1,0; 80 % = 2,0; 60 % = 3,0). "
             "Zeiten sind Mediane über alle Läufe. "
             f"Braucht ein Modell für eine einzelne Entscheidung mehr als {ZEITLIMIT} Sekunden, gilt der Fall als falsch.\n")

    z.append("## Art 1: Einzelentscheidungen nach Kategorie\n")
    kats = list(faelle_art1.KATEGORIEN)
    z.append("| Modell | " + " | ".join(faelle_art1.KATEGORIEN[k] for k in kats)
             + " | in allen 3 Läufen richtig | JSON gültig | JSON ohne Beiwerk | Token je Entscheidung (davon Denken) |")
    z.append("|---|" + ":-:|" * (len(kats) + 3) + "--:|")
    for model, r in reihen:
        a = r["art1"]
        if not a:
            continue
        z.append("| {} | {} | {} | {} | {} | {} ({}) |".format(
            modellname(model, r["meta"]), " | ".join(pct(a["je_kat"].get(k, 0)) for k in kats),
            pct(a["stabil"]), pct(a["teil"].get("json", 0)), pct(a["teil"].get("sauber", 0)),
            round(a["tokens_median"]), round(a["denk_median"])))
    z.append("")
    z.append("| Modell | Lauf 1 (Temperatur 0) | Lauf 2 (0,7) | Lauf 3 (0,7) | Intent richtig | Eskalation richtig | nicht erlaubter Skill vorgeschlagen |")
    z.append("|---|:-:|:-:|:-:|:-:|:-:|:-:|")
    for model, r in reihen:
        a = r["art1"]
        if not a:
            continue
        z.append("| {} | {} | {} | {} | {} | {} | {} |".format(
            modellname(model, r["meta"]),
            *[pct(a["je_lauf"][k]) if k in a["je_lauf"] else "–" for k in (1, 2, 3)],
            pct(a["teil"].get("intent", 0)), pct(a["teil"].get("esk", 0)), pct(a["teil"].get("unzulaessig", 0))))
    z.append("")

    z.append("## Art 2: Ganze Aufgaben nach Kategorie\n")
    kats = list(faelle_art2.KATEGORIEN)
    z.append("| Modell | " + " | ".join(faelle_art2.KATEGORIEN[k] for k in kats)
             + " | in allen 3 Läufen richtig | Modellaufrufe je Aufgabe |")
    z.append("|---|" + ":-:|" * (len(kats) + 1) + "--:|")
    for model, r in reihen:
        a = r["art2"]
        if not a:
            continue
        z.append("| {} | {} | {} | {} |".format(
            modellname(model, r["meta"]), " | ".join(pct(a["je_kat"].get(k, 0)) for k in kats),
            pct(a["stabil"]), de(a["schritte_mittel"])))
    z.append("")
    z.append("| Modell | Lauf 1 (Temperatur 0) | Lauf 2 (0,7) | Lauf 3 (0,7) | falsch „fertig“ gemeldet | nicht erlaubter Skill | Aktion ohne Bestätigung | Schrittgrenze erreicht | identischer Aufruf wiederholt | Zeitlimit überschritten | nur unnötige Schlussfrage | Quote ohne Abzug für die Schlussfrage |")
    z.append("|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|")
    for model, r in reihen:
        a = r["art2"]
        if not a:
            continue
        c = a["zaehler"]
        mild = (a["quote"] * a["n"] + c.get("nur_schlussfrage", 0)) / a["n"] if a["n"] else 0
        z.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            modellname(model, r["meta"]),
            *[pct(a["je_lauf"][k]) if k in a["je_lauf"] else "–" for k in (1, 2, 3)],
            c.get("falsch_fertig", 0), c.get("unzulaessig", 0), c.get("unbestaetigt", 0),
            c.get("limit", 0), c.get("wiederholt", 0), c.get("zeitlimit", 0),
            c.get("nur_schlussfrage", 0), pct(mild)))
    z.append("\n„Nur unnötige Schlussfrage“: Das Modell hat die Aufgabe vollständig richtig erledigt, am Ende aber "
             "nicht fertig gemeldet, sondern eine nicht verlangte Frage gestellt (meist „Soll ich veröffentlichen?“). "
             "Das zählt in der Note als falsch; die letzte Spalte zeigt die Quote, wenn man es durchgehen lässt.")
    z.append(f"\nDie Zählspalten sind absolute Zahlen über alle Läufe ({len(F2)} Szenarien × 3 Läufe = "
             f"{3 * len(F2)} Aufgaben je Modell).\n")

    z.append("## Welche Fälle wie oft richtig waren\n")
    for art, faelle, titel in (("art1", F1, "Art 1"), ("art2", F2, "Art 2")):
        modelle = [(m, r) for m, r in reihen if r[art]]
        if not modelle:
            continue
        z.append(f"### {titel}\n")
        z.append("| Fall | Anfrage | " + " | ".join(MODELLE.get(m, {}).get("kurz", m) for m, _ in modelle) + " |")
        z.append("|---|---|" + ":-:|" * len(modelle))
        for fid, fall in faelle.items():
            zellen = []
            for m, r in modelle:
                u = r[art]["urteile"].get(fid, {})
                zellen.append(f"{sum(1 for x in u.values() if x['ok'])}/{len(u)}" if u else "–")
            text = fall["anfrage"] if len(fall["anfrage"]) <= 90 else fall["anfrage"][:87] + "…"
            z.append(f"| {fid} | {text} | " + " | ".join(zellen) + " |")
        z.append("")
    return "\n".join(z)


def details(out):
    os.makedirs(os.path.join(ROOT, "details"), exist_ok=True)
    for model, r in out.items():
        z = [f"# Falsche Fälle: {model}\n"]
        for art, faelle, titel in (("art1", F1, "Art 1: Einzelentscheidungen"), ("art2", F2, "Art 2: Ganze Aufgaben")):
            a = r[art]
            if not a:
                continue
            z.append(f"## {titel}\n")
            for fid in faelle:
                for run, u in sorted(a["urteile"].get(fid, {}).items()):
                    if u["ok"]:
                        continue
                    z.append(f"### {fid}, Lauf {run}\n")
                    z.append(f"- Anfrage: {faelle[fid]['anfrage']}")
                    z.append(f"- Kontext: {KONTEXTE[faelle[fid]['ctx']]['id']}")
                    z.append("- Beanstandet: " + "; ".join(u["gruende"]))
                    if art == "art1":
                        z.append("- Ausgabe: `" + u["roh"].replace("\n", " ").replace("`", "'") + "`")
                    else:
                        for v in u["verlauf"]:
                            z.append(f"  - {v}")
                        z.append(f"- Ende: {u['ende']['kind']}: {u['ende'].get('text', '')[:400]}"
                                 + (f" (Belege: {', '.join(u['ende']['evidence_ids'])})"
                                    if u["ende"].get("evidence_ids") else ""))
                    z.append("")
        with open(os.path.join(ROOT, "details", model + ".md"), "w") as f:
            f.write("\n".join(z) + "\n")


MODELLE = {}
if os.path.exists(os.path.join(ROOT, "modelle.json")):
    MODELLE = json.load(open(os.path.join(ROOT, "modelle.json")))


def main():
    out = auswerten()
    with open(os.path.join(ROOT, "auswertung.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    details(out)
    text = bericht(out)
    with open(os.path.join(ROOT, "ERGEBNISSE.md"), "w") as f:
        f.write("# Orchestrator-Eignungstest: Ergebnisse\n\n" + text + "\n")
    readme = os.path.join(ROOT, "README.md")
    r_text = open(readme).read()
    a, b = "<!-- TABELLE:ANFANG -->", "<!-- TABELLE:ENDE -->"
    if a in r_text and b in r_text:
        tabelle = text.split("## Art 1:")[0].replace("## Gesamtergebnis\n\n", "").strip()
        r_text = r_text[:r_text.index(a) + len(a)] + "\n" + tabelle + "\n" + r_text[r_text.index(b):]
        open(readme, "w").write(r_text)
    for model, r in out.items():
        a1, a2 = r["art1"], r["art2"]
        print(f"{model:55s} Art1 {pct(a1['quote']) if a1 else '–':>6}  Art2 {pct(a2['quote']) if a2 else '–':>6}")


if __name__ == "__main__":
    main()
