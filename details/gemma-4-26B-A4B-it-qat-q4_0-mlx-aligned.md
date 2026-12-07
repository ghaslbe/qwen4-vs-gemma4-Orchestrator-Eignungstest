# Falsche Fälle: gemma-4-26B-A4B-it-qat-q4_0-mlx-aligned

## Art 1: Einzelentscheidungen

### K03, Lauf 1

- Anfrage: Schau bitte im Firmenwiki von Nordwerk nach, was dort zu ABS steht.
- Kontext: privat.hobby.auto
- Beanstandet: kind call_tools statt cannot_proceed/ask_user
- Ausgabe: `{   "kind": "call_tools",   "intent": "wissen",   "eskalieren": false,   "actions": [     {       "skill_id": "wiki_search",       "arguments": {         "query": "Nordwerk"       }     }   ],   "question": "",   "answer": {},   "reason": "",   "rationale": "Ich suche im aktuellen Wiki nach dem Begriff 'Nordwerk', um festzustellen, ob Informationen dazu im vorliegenden Kontext verfügbar sind." }`

