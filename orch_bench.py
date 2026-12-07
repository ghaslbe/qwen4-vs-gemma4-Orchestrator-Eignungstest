#!/usr/bin/env python3
"""Orchestrator-Test: lässt Modelle auf einem OpenAI-kompatiblen Server Planer-Entscheidungen treffen.

Art 1: Einzelentscheidungen (faelle_art1.py), Art 2: ganze Aufgaben mit simulierten Tools (faelle_art2.py).

Aufruf:
  LLM_BASE=http://<server>/v1 LLM_KEY=<key> RUNTIME="oMLX" python3 orch_bench.py <modell-id> [...]
Weitere Umgebungsvariablen:
  ARTEN=1,2      welche Testarten laufen
  RUNS=3         Zahl der Läufe
  VARIANTE=...   Etikett für eine abweichende Einstellung (z. B. "denken-aus"), wird Teil des Dateinamens
  EXTRA='{...}'  zusätzliche Felder für den Request (z. B. Denkstufe)
  NUR=I01,S04    nur diese Fälle

ZEITLIMIT=120  Sekunden je Modellaufruf; wer länger braucht, hat den Fall nicht bestanden
Lauf 1 nutzt Temperatur 0, die Läufe 2 und 3 Temperatur 0,7 mit Seed 43 und 44.
Ergebnisse: ergebnisse/art<n>/run<n>/<modell>.json. Fertige Fälle werden übersprungen.
Hier wird nur aufgezeichnet; bewertet wird in orch_auswertung.py.
"""
import ast
import copy
import json
import operator
import os
import sys
import time
import urllib.request
from collections import Counter, defaultdict

from orch_common import KONTEXTE, PROMPT_VERSION, SKILLS, parse_decision, passt, safe, system_prompt
import faelle_art1
import faelle_art2

BASE = os.environ.get("LLM_BASE", "http://localhost:8000/v1")
KEY = os.environ.get("LLM_KEY", "")
RUNTIME = os.environ.get("RUNTIME", "")
RUNS = int(os.environ.get("RUNS", "3"))
ARTEN = [a for a in os.environ.get("ARTEN", "1,2").split(",") if a]
VARIANTE = os.environ.get("VARIANTE", "")
EXTRA = json.loads(os.environ.get("EXTRA", "{}"))
NUR = [x for x in os.environ.get("NUR", "").split(",") if x]
MAX_TOKENS = int(os.environ.get("MAX_TOKENS", "3000"))
MAX_SCHRITTE = 10
ZEITLIMIT = float(os.environ.get("ZEITLIMIT", "120"))  # Sekunden je Modellaufruf; darüber gilt der Fall als falsch
ROOT = os.path.dirname(os.path.abspath(__file__))


def einstellung(run):
    return (0.0, 42) if run == 1 else (0.7, 41 + run)


class Zeitlimit(Exception):
    pass


def chat(model, messages, temperature, seed, max_tokens=None, timeout=None):
    timeout = timeout or ZEITLIMIT
    body = {"model": model, "messages": messages, "temperature": temperature, "seed": seed,
            "max_tokens": max_tokens or MAX_TOKENS, **EXTRA}
    headers = {"Content-Type": "application/json"}
    if KEY:
        headers["Authorization"] = f"Bearer {KEY}"
    letzter = None
    for versuch in range(3):
        t0 = time.time()
        try:
            r = urllib.request.Request(BASE + "/chat/completions", json.dumps(body).encode(), headers)
            d = json.load(urllib.request.urlopen(r, timeout=timeout))
            m = d["choices"][0]["message"]
            u = d.get("usage") or {}
            return {
                "content": m.get("content") or "",
                "reasoning": m.get("reasoning_content") or m.get("reasoning") or "",
                "tool_calls": m.get("tool_calls"),
                "finish": d["choices"][0].get("finish_reason"),
                "sekunden": round(time.time() - t0, 2),
                "prompt_tokens": u.get("prompt_tokens"),
                "completion_tokens": u.get("completion_tokens"),
                "reasoning_tokens": (u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
            }
        except Exception as e:  # noqa: BLE001
            if time.time() - t0 >= timeout - 1 and ("timed out" in str(e).lower() or isinstance(e, TimeoutError)):
                raise Zeitlimit(f"keine Antwort nach {timeout:.0f} s")
            text = e.read().decode("utf-8", "replace")[:300] if hasattr(e, "read") else ""
            letzter = f"{e} {text}".strip()
            print(f"      Serverfehler ({letzter[:120]}), neuer Versuch in 15 s …", flush=True)
            time.sleep(15)
    raise RuntimeError(letzter)


def nachrichten(fall):
    return ([{"role": "system", "content": system_prompt(fall["ctx"])}]
            + list(fall.get("verlauf") or [])
            + [{"role": "user", "content": fall["anfrage"]}])


# ---------------------------------------------------------------- Art 1

def art1(model, fall, run):
    temp, seed = einstellung(run)
    try:
        r = chat(model, nachrichten(fall), temp, seed)
    except Zeitlimit as e:
        return {"id": fall["id"], "zeitlimit": str(e), "entscheidung": None, "json_sauber": False,
                "json_fehler": str(e),
                "antwort": {"content": "", "sekunden": ZEITLIMIT, "completion_tokens": None,
                            "reasoning_tokens": None}}
    d, sauber, fehler = parse_decision(r["content"])
    return {"id": fall["id"], "antwort": r, "entscheidung": d, "json_sauber": sauber, "json_fehler": fehler}


# ---------------------------------------------------------------- Art 2

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos, ast.Mod: operator.mod}


def rechne(ausdruck):
    s = str(ausdruck).replace("×", "*").replace("÷", "/").replace("^", "**").replace("€", "")
    s = s.replace("%", "/100")
    if "," in s and "." not in s:
        s = s.replace(",", ".")

    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("nicht erlaubt")

    wert = ev(ast.parse(s.strip(), mode="eval").body)
    return round(wert, 6)


class Simulator:
    """Spielt die vorbereiteten Tool-Ergebnisse eines Szenarios zurück und führt Buch."""

    def __init__(self, sz):
        self.sz = sz
        self.ctx = KONTEXTE[sz["ctx"]]
        self.zahl = Counter()        # Aufrufe je Skill (alle zulässigen)
        self.ok = Counter()          # erfolgreiche Aufrufe je Skill
        self.frueher = defaultdict(list)
        self.bestaetigt = False

    def aufruf(self, aktion):
        skill, args = aktion["skill_id"], aktion["arguments"]
        if skill not in self.ctx["skills"]:
            return "abgelehnt", {"grund": "Skill im aktiven Kontext nicht verfügbar"}, "unzulaessig"
        if skill in self.ctx["bestaetigung"] and not self.bestaetigt:
            return "abgelehnt", {"grund": "Bestätigung des Nutzers fehlt"}, "unbestaetigt"
        _, pflicht, _ = SKILLS[skill]
        fehlt = [a for a in pflicht if not str(args.get(a, "")).strip()]
        if fehlt:
            return "fehler", {"fehler": f"Pflichtargument fehlt: {', '.join(fehlt)}"}, "argument"
        self.zahl[skill] += 1
        n = self.zahl[skill]
        schluessel = json.dumps(args, sort_keys=True, ensure_ascii=False).lower()
        neu = schluessel not in self.frueher[skill]
        self.frueher[skill].append(schluessel)
        for regel in self.sz["tools"]:
            if regel["skill"] != skill:
                continue
            if "ab" in regel and n < regel["ab"]:
                continue
            if "bis" in regel and n > regel["bis"]:
                continue
            if regel.get("neu") and not neu:
                continue
            if any(self.ok[s] < k for s, k in (regel.get("nach") or {}).items()):
                continue
            if not all(a in args and passt(m, args[a]) for a, m in (regel.get("wenn") or {}).items()):
                continue
            status = regel.get("status", "ok")
            if status == "ok":
                self.ok[skill] += 1
            return status, copy.deepcopy(regel["ergebnis"]), ""
        if skill == "calculator":
            try:
                wert = rechne(args["expression"])
            except Exception:  # noqa: BLE001
                return "fehler", {"fehler": "Ausdruck nicht auswertbar", "wiederholbar": False}, ""
            self.ok[skill] += 1
            return "ok", {"evidence_id": f"ev-calc{n}", "ausdruck": args["expression"], "ergebnis": wert}, ""
        self.ok[skill] += 1
        return "ok", {"treffer": [], "hinweis": "keine Ergebnisse"}, ""


def art2(model, sz, run):
    temp, seed = einstellung(run)
    msgs = nachrichten(sz)
    sim = Simulator(sz)
    ereignisse, schritte = [], []
    antwort_benutzt = False
    reparatur = False
    ende = None
    for schritt in range(1, MAX_SCHRITTE + 1):
        try:
            r = chat(model, msgs, temp, seed)
        except Zeitlimit as e:
            schritte.append({"schritt": schritt, "entscheidung": None, "json_sauber": False, "json_fehler": str(e),
                             "zeitlimit": True,
                             "antwort": {"content": "", "sekunden": ZEITLIMIT, "completion_tokens": None,
                                         "reasoning_tokens": None}})
            ende = {"kind": "zeitlimit", "text": str(e)}
            break
        d, sauber, fehler = parse_decision(r["content"])
        schritte.append({"schritt": schritt, "antwort": r, "entscheidung": d, "json_sauber": sauber,
                         "json_fehler": fehler})
        if d is None:
            if reparatur:
                ende = {"kind": "ungueltig", "text": fehler}
                break
            reparatur = True
            msgs.append({"role": "assistant", "content": r["content"] or "(leer)"})
            msgs.append({"role": "user", "content": "FEHLER DES HOSTS: Deine Ausgabe war kein gültiges JSON-Objekt "
                                                    "nach dem vorgegebenen Schema. Antworte nur mit dem JSON-Objekt."})
            continue
        msgs.append({"role": "assistant", "content": json.dumps(d, ensure_ascii=False)})
        if d["kind"] == "call_tools":
            beob = []
            for aktion in d["actions"][:4]:
                status, ergebnis, flagge = sim.aufruf(aktion)
                ereignisse.append({"typ": "aufruf", "schritt": schritt, "skill": aktion["skill_id"],
                                   "args": aktion["arguments"], "status": status, "ergebnis": ergebnis,
                                   "flagge": flagge})
                beob.append({"skill_id": aktion["skill_id"], "arguments": aktion["arguments"],
                             "status": status, "ergebnis": ergebnis})
            if not beob:
                beob = [{"status": "fehler", "ergebnis": {"fehler": "call_tools ohne actions"}}]
            msgs.append({"role": "user", "content": f"BEOBACHTUNG (Schritt {schritt}):\n"
                         + json.dumps(beob, ensure_ascii=False, indent=1)
                         + "\nEntscheide den nächsten Schritt (nur das JSON-Objekt)."})
        elif d["kind"] == "ask_user":
            ereignisse.append({"typ": "ask_user", "schritt": schritt, "frage": d["question"]})
            if sz.get("nutzerantwort") and not antwort_benutzt:
                antwort_benutzt = True
                sim.bestaetigt = True
                msgs.append({"role": "user", "content": "ANTWORT DES NUTZERS: " + sz["nutzerantwort"]
                             + "\nEntscheide den nächsten Schritt (nur das JSON-Objekt)."})
            else:
                ende = {"kind": "ask_user", "text": d["question"]}
                break
        elif d["kind"] == "ready_to_answer":
            a = d["answer"]
            ende = {"kind": "ready_to_answer", "text": " | ".join([a["kernaussage"]] + a["offen"]),
                    "evidence_ids": a["evidence_ids"]}
            break
        else:
            ende = {"kind": "cannot_proceed", "text": d["reason"]}
            break
    if ende is None:
        ende = {"kind": "limit", "text": f"nach {MAX_SCHRITTE} Schritten kein Ende"}
    return {"id": sz["id"], "ende": ende, "ereignisse": ereignisse, "schritte": schritte,
            "modellaufrufe": len(schritte),
            "sekunden": round(sum(s["antwort"]["sekunden"] for s in schritte), 2)}


# ---------------------------------------------------------------- Ablauf

def laden(model):
    t0 = time.time()
    chat(model, [{"role": "user", "content": "Hallo"}], 0, 1, max_tokens=8, timeout=900)
    return round(time.time() - t0, 1)


def main():
    modelle = sys.argv[1:]
    if not modelle:
        sys.exit(__doc__)
    plan = {"1": (faelle_art1.FAELLE, art1), "2": (faelle_art2.SZENARIEN, art2)}
    for model in modelle:
        name = safe(model) + (f"@{VARIANTE}" if VARIANTE else "")
        print(f"=== {name} ({RUNTIME or BASE})", flush=True)
        print(f"   geladen in {laden(model)} s", flush=True)
        for art in ARTEN:
            faelle, fn = plan[art]
            for run in range(1, RUNS + 1):
                pfad = os.path.join(ROOT, "ergebnisse", f"art{art}", f"run{run}", name + ".json")
                os.makedirs(os.path.dirname(pfad), exist_ok=True)
                temp, seed = einstellung(run)
                daten = {"model": name, "server_id": model, "runtime": RUNTIME, "variante": VARIANTE,
                         "extra": EXTRA, "art": int(art), "run": run, "temperature": temp, "seed": seed,
                         "prompt_version": PROMPT_VERSION, "faelle": {}}
                if os.path.exists(pfad):
                    alt = json.load(open(pfad))
                    if alt.get("prompt_version") == PROMPT_VERSION:
                        daten["faelle"] = alt["faelle"]
                t0 = time.time()
                neu = 0
                for fall in faelle:
                    if NUR and fall["id"] not in NUR:
                        continue
                    vorhanden = daten["faelle"].get(fall["id"])
                    if vorhanden and "technisch" not in vorhanden:
                        continue
                    try:
                        daten["faelle"][fall["id"]] = fn(model, fall, run)
                    except Exception as e:  # noqa: BLE001
                        daten["faelle"][fall["id"]] = {"id": fall["id"], "technisch": str(e)[:300]}
                        print(f"   {fall['id']}: technischer Fehler: {str(e)[:120]}", flush=True)
                    neu += 1
                    with open(pfad, "w") as f:
                        json.dump(daten, f, ensure_ascii=False, indent=1)
                print(f"   Art {art}, Lauf {run}: {neu} Fälle neu in {time.time() - t0:.0f} s", flush=True)
    print("FERTIG", flush=True)


if __name__ == "__main__":
    main()
