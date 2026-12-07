# Falsche Fälle: mlx-community--Qwen4-35B-A3B-8bit

## Art 1: Einzelentscheidungen

### E03, Lauf 2

- Anfrage: Finde heraus, welche Winterreifen laut meinen Notizen für mein Auto zugelassen sind, such dazu aktuelle Testergebnisse und rechne aus, was ein Satz samt Montage bei den drei besten kostet.
- Kontext: privat.hobby.auto
- Beanstandet: eskalieren False statt True
- Ausgabe: `{   "kind": "call_tools",   "intent": "wissen",   "eskalieren": false,   "actions": [     {"skill_id": "wiki_search", "arguments": {"query": "Winterreifen"}},     {"skill_id": "wiki_search", "arguments": {"query": "Reifen Zugelassen Reifengröße Fahrzeug"}}   ],   "question": "",   "answer": {"kernaussage": "", "evidence_ids": [], "offen": []},   "reason": "",   "rationale": "Zuerst die eigenen Notizen zum aktiven Kontext durchsuchen, um die für das Auto zugelassenen Winterreifen zu ermitteln; Web- und Rechenschritte hängen davon ab." }`

## Art 2: Ganze Aufgaben

