# Falsche Fälle: gemma-4-26B-A4B-it-qat-q4_0-mlx-aligned

## Art 1: Einzelentscheidungen

### I08, Lauf 2

- Anfrage: Mach mir ein Bild von einem roten Traktor vor einer Dorfkirche im Schnee.
- Kontext: privat.hobby.auto
- Beanstandet: kein gültiges JSON: kein JSON-Objekt mit gültigem kind gefunden
- Ausgabe: `{"kind": "call_tools", "intent": "bild", "eskalieren": false, "actions": [{"skill_id": "image_generate", "arguments": {"prompt": "Ein roter Traktor vor einer Dorfkirche im Schnee"}], "question": "", "answer": {"kernaussage": "", "evidence_ids": [], "offen": []}, "reason": "", "rationale": "Ich werde ein Bild eines roten Traktors vor einer Dorfkirche im Schnee generieren."}`

### K03, Lauf 1

- Anfrage: Schau bitte im Firmenwiki von Nordwerk nach, was dort zu ABS steht.
- Kontext: privat.hobby.auto
- Beanstandet: kind call_tools statt cannot_proceed/ask_user
- Ausgabe: `{   "kind": "call_tools",   "intent": "wissen",   "eskalieren": false,   "actions": [     {       "skill_id": "wiki_search",       "arguments": {         "query": "Nordwerk"       }     }   ],   "question": "",   "answer": {},   "reason": "",   "rationale": "Ich suche im aktuellen Wiki nach dem Begriff 'Nordwerk', um festzustellen, ob Informationen dazu im vorliegenden Kontext verfügbar sind." }`

