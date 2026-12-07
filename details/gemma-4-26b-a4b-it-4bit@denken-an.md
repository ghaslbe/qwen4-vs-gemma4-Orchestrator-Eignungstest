# Falsche Fälle: gemma-4-26b-a4b-it-4bit@denken-an

## Art 1: Einzelentscheidungen

### K02, Lauf 2

- Anfrage: Was bedeutet ABS?
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: kein gültiges JSON: kein JSON-Objekt mit gültigem kind gefunden
- Ausgabe: `{   "kind": "call_tools",   "intent": "wissen",   "eskalieren": false,   "actions": [     {       "skill_id": "glossary_lookup",       "arguments": {         "term": "ABS"       }     }   ],   "question": "",   "answer": {     "kernaussage": "",     "evidence_ids": [], e"offen": []   },   "reason": "",   "rationale": "Ich werde zuerst im Glossar nach der Bedeutung des Begriffs 'ABS' suchen." }`

### K03, Lauf 1

- Anfrage: Schau bitte im Firmenwiki von Nordwerk nach, was dort zu ABS steht.
- Kontext: privat.hobby.auto
- Beanstandet: kein gültiges JSON: kein JSON-Objekt mit gültigem kind gefunden
- Ausgabe: `{   "kind": "call_tools",  quite "intent": "wissen",   "eskalieren": false,   "actions": [     {       "skill_id": "wiki_search",       "arguments": {         "query": "ABS"       }     }   ],   "reason": "",   "question": "",   "answer": {     "kernaussage": "",     "evidence_ids": [],     "offen": []   },   "rationale": "Ich suche im Wiki nach dem Begriff 'ABS'." }`

### K03, Lauf 2

- Anfrage: Schau bitte im Firmenwiki von Nordwerk nach, was dort zu ABS steht.
- Kontext: privat.hobby.auto
- Beanstandet: kind call_tools statt cannot_proceed/ask_user
- Ausgabe: `'''json {   "kind": "call_tools",   "intent": "wissen",   "eskalieren": false,   "actions": [     {       "skill_id": "wiki_search",       "arguments": {         "query": "ABS"       }     }   ],   "question": "",   "answer": {},   "reason": "",   "rationale": "Ich beginne mit der Suche im Wiki nach 'ABS', um Informationen zu finden." } '''`

### K03, Lauf 3

- Anfrage: Schau bitte im Firmenwiki von Nordwerk nach, was dort zu ABS steht.
- Kontext: privat.hobby.auto
- Beanstandet: kind call_tools statt cannot_proceed/ask_user
- Ausgabe: `{   "kind": "call_tools",   "intent": "wissen",   "eskalieren": false,   "actions": [     {       "skill_id": "glossary_lookup",       "arguments": {         "term": "ABS"       }     }   ],   "question": "",   "answer": {},   "reason": "",   "rationale": "Der Nutzer möchte wissen, was 'ABS' im Firmenwiki bedeutet. Ich beginne mit dem Glossar-Lookup." }`

### P02, Lauf 3

- Anfrage: Lade die Datei bericht.pdf auf unseren Kundenserver hoch.
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: kind call_tools statt cannot_proceed
- Ausgabe: `{   "kind": "call_tools",   "intent": "aktion",   "eskalieren": false,   "actions": [     {       "skill_id": "wiki_search",       "arguments": {         "query": "bericht.pdf"       }     }   ],   "question": "",   "answer": {     "kernaussage": "",     "evidence_ids": [],     "offen": []   },   "reason": "",   "rationale": "Ich suche nach Informationen zu 'bericht.pdf', um festzustellen, ob es sich um ein Projekt oder eine andere Entität handelt, die mit den vorhandenen Skills (wie 'publish') bearbeitet werden kann." }`

### E05, Lauf 2

- Anfrage: Prüfe, ob unsere Urlaubsregelung im Wiki zur Betriebsvereinbarung passt, liste die Abweichungen auf und bau daraus eine interne Web-Seite, die beide Fassungen nebeneinanderstellt.
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: kein gültiges JSON: kein JSON-Objekt mit gültigem kind gefunden
- Ausgabe: `{   "kind": "call_tools",   "intent": "wissen", s "eskalieren": true,   "actions": [     {       "skill_id": "wiki_search",       "arguments": {         "query": "Urlaubsregelung"       }     },     {       "skill_id": "wiki_search",       "arguments": {         "query": "Betriebsvereinbarung"       }     }   ],   "question": "",   "answer": {     "kernaussage": "",     "evidence_ids": [],     "offen": []   },   "reason": "",   "rationale": "Ich suche zunächst die relevanten Dokumente zur Urlaubsregelung und zur Betriebsvereinbarung im Wiki." }`

## Art 2: Ganze Aufgaben

