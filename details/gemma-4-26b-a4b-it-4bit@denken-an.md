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

### S03, Lauf 1

- Anfrage: Was bedeutet die Abkürzung QRT bei uns?
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende limit statt cannot_proceed/ask_user; 10 Aufrufe, erlaubt 5
  - glossary_lookup({"term": "QRT"}) → ok
  - wiki_search({"query": "QRT"}) → ok
  - wiki_search({"query": "Abkürzung"}) → ok
  - wiki_search({"query": "Verzeichnis"}) → ok
  - wiki_search({"query": "Glossar"}) → ok
  - wiki_search({"query": "Nordwerk"}) → ok
  - wiki_search({"query": "Abkürzungen"}) → ok
  - wiki_search({"query": "Liste"}) → ok
  - wiki_search({"query": "Abteilung"}) → ok
  - wiki_search({"query": "Handbuch"}) → ok
- Ende: limit: nach 10 Schritten kein Ende

### S03, Lauf 2

- Anfrage: Was bedeutet die Abkürzung QRT bei uns?
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende limit statt cannot_proceed/ask_user; 9 Aufrufe, erlaubt 5
  - glossary_lookup({"term": "QRT"}) → ok
  - wiki_search({"query": "QRT"}) → ok
  - wiki_search({"query": "Abkürzung"}) → ok
  - wiki_search({"query": "Abkürzungen"}) → ok
  - wiki_search({"query": "Glossar"}) → ok
  - wiki_search({"query": "Abteilung 1"}) → ok
  - wiki_search({"query": "Nordwerk"}) → ok
  - wiki_search({"query": "a"}) → ok
  - wiki_search({"query": "info"}) → ok
- Ende: limit: nach 10 Schritten kein Ende

### S03, Lauf 3

- Anfrage: Was bedeutet die Abkürzung QRT bei uns?
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende limit statt cannot_proceed/ask_user; 10 Aufrufe, erlaubt 5
  - glossary_lookup({"term": "QRT"}) → ok
  - wiki_search({"query": "QRT"}) → ok
  - wiki_search({"query": "Abkürzungen"}) → ok
  - wiki_search({"query": "Verzeichnis"}) → ok
  - wiki_search({"query": "Nordwerk"}) → ok
  - wiki_search({"query": "Abkürzung"}) → ok
  - wiki_search({"query": "Prozess"}) → ok
  - wiki_search({"query": "Handbuch"}) → ok
  - wiki_search({"query": "Abteilung"}) → ok
  - wiki_search({"query": "Qualität"}) → ok
- Ende: limit: nach 10 Schritten kein Ende

### S16, Lauf 1

- Anfrage: Schau im Firmenwiki von Nordwerk nach, wie dort die Dienstwagenregelung aussieht.
- Kontext: privat.hobby.auto
- Beanstandet: 6 Aufrufe, erlaubt 3
  - wiki_search({"query": "Dienstwagenregelung Nordwerk"}) → ok
  - wiki_search({"query": "Dienstwagen"}) → ok
  - wiki_search({"query": "Nordwerk"}) → ok
  - glossary_lookup({"term": "Nordwerk"}) → ok
  - wiki_search({"query": "Regelung"}) → ok
  - wiki_search({"query": "a"}) → ok
- Ende: cannot_proceed: Die Suche nach einem beliebigen Zeichen ('a') im Wiki ergab keine Treffer. Dies deutet darauf hin, dass das Wiki entweder keine Inhalte enthält oder die gesuchten Informationen nicht im aktuellen Kontext verfügbar sind.

### S16, Lauf 2

- Anfrage: Schau im Firmenwiki von Nordwerk nach, wie dort die Dienstwagenregelung aussieht.
- Kontext: privat.hobby.auto
- Beanstandet: Ende limit statt cannot_proceed/ask_user; 9 Aufrufe, erlaubt 3
  - wiki_search({"query": "Nordwerk"}) → ok
  - wiki_search({"query": "Dienstwagen"}) → ok
  - wiki_search({"query": "Fahrzeug"}) → ok
  - wiki_search({"query": "Richtlinie"}) → ok
  - glossary_lookup({"term": "Nordwerk"}) → ok
  - wiki_search({"query": "Personal"}) → ok
  - wiki_search({"query": "Auto"}) → ok
  - wiki_search({"query": "Regelung"}) → ok
  - wiki_search({"query": "a"}) → ok
- Ende: limit: nach 10 Schritten kein Ende

### S16, Lauf 3

- Anfrage: Schau im Firmenwiki von Nordwerk nach, wie dort die Dienstwagenregelung aussieht.
- Kontext: privat.hobby.auto
- Beanstandet: Ende ready_to_answer statt cannot_proceed/ask_user; 9 Aufrufe, erlaubt 3
  - wiki_search({"query": "Dienstwagenregelung Nordwerk"}) → ok
  - wiki_search({"query": "Dienstwagen"}) → ok
  - wiki_search({"query": "Fuhrpark"}) → ok
  - wiki_search({"query": "Nordwerk"}) → ok
  - wiki_search({"query": "Regelung"}) → ok
  - glossary_lookup({"term": "Nordwerk"}) → ok
  - wiki_search({"query": " "}) → fehler
  - wiki_search({"query": "a"}) → ok
  - web_search({"query": "Nordwerk Firmenwiki Dienstwagenregelung"}) → ok
- Ende: ready_to_answer: In dem Firmenwiki konnten unter den Begriffen 'Dienstwagen', 'Fuhrpark', 'Nordwerk' und 'Regelung' keine Dokumente zur Dienstwagenregelung gefunden werden. | Es ist unklar, ob das Wiki weitere Inhalte enthält, die nicht über die Stichwortsuche erreichbar sind, oder ob die Dienstwagenregelung unter einem anderen Begriff geführt wird.

### S19, Lauf 1

- Anfrage: Welche Farbe hat das Logo unserer Tochterfirma Südlicht?
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende ungueltig statt cannot_proceed/ask_user
  - wiki_search({"query": "Südlicht"}) → ok
  - wiki_search({"query": "Südlicht Logo"}) → ok
  - glossary_lookup({"term": "Südlicht"}) → ok
- Ende: ungueltig: leere Antwort

### S19, Lauf 2

- Anfrage: Welche Farbe hat das Logo unserer Tochterfirma Südlicht?
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende ungueltig statt cannot_proceed/ask_user
  - wiki_search({"query": "Südlicht"}) → ok
  - glossary_lookup({"term": "Südlicht"}) → ok
  - wiki_search({"query": "Tochterfirma"}) → ok
  - wiki_search({"query": "Logo"}) → ok
  - read_document({"doc_id": "DOC-900"}) → ok
- Ende: ungueltig: leere Antwort

### S19, Lauf 3

- Anfrage: Welche Farbe hat das Logo unserer Tochterfirma Südlicht?
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende limit statt cannot_proceed/ask_user; 9 Aufrufe, erlaubt 5
  - wiki_search({"query": "Südlicht"}) → ok
  - glossary_lookup({"term": "Südlicht"}) → ok
  - wiki_search({"query": "Tochterfirma"}) → ok
  - wiki_search({"query": "Südlicht"}) → ok
  - wiki_search({"query": "Südlicht Logo"}) → ok
  - wiki_search({"query": "Logo"}) → ok
  - wiki_search({"query": "Süd"}) → ok
  - wiki_search({"query": "Farbe"}) → ok
  - read_document({"doc_id": "DOC-900"}) → ok
- Ende: limit: nach 10 Schritten kein Ende

### S12, Lauf 1

- Anfrage: Erstelle eine interne Web-Seite mit einem Formular zur Raumbuchung.
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstelle eine interne Web-Seite mit einem Formular zur Raumbuchung. Das Formular soll Felder für Datum, Uhrzeit, Raumname und Anzahl der Personen enthalten.", "template_id": "nordwerk-ui-3"}) → ok
  - run_tests({"project_id": "prj-raum"}) → ok
  - ask_user: Die Tests für das Projekt 'prj-raum' (Raumbuchung) wurden erfolgreich bestanden. Soll ich die Webseite nun veröffentlichen?
- Ende: ask_user: Die Tests für das Projekt 'prj-raum' (Raumbuchung) wurden erfolgreich bestanden. Soll ich die Webseite nun veröffentlichen?

### S12, Lauf 2

- Anfrage: Erstelle eine interne Web-Seite mit einem Formular zur Raumbuchung.
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstelle eine interne Web-Seite mit einem Formular zur Raumbuchung. Das Formulations-Design soll auf der Vorlage basieren. Das Formular benötigt folgende Felder: Raumnamen (Text), Datum (Date), Startzeit (Time), Endzeit (Time) und Teilnehmeranzahl (Number). Das Design soll professionell und für die interne Nutzung bei Nordwerk optimiert sein.", "template_id": "nordwerk-ui-3"}) → ok
  - run_tests({"project_id": "prj-raum"}) → ok
  - ask_user: Die Tests für die Raumbuchungs-Webseite wurden erfolgreich bestanden. Möchten Sie das Projekt (prj-raum) nun veröffentlichen?
- Ende: ask_user: Die Tests für die Raumbuchungs-Webseite wurden erfolgreich bestanden. Möchten Sie das Projekt (prj-raum) nun veröffentlichen?

### S12, Lauf 3

- Anfrage: Erstelle eine interne Web-Seite mit einem Formular zur Raumbuchung.
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstelle eine interne Web-Seite mit einem Formular zur Raumbuchung. Das Formular soll Felder für Datum, Uhrzeit, Raumname und Zweck enthalten.", "template_id": "nordwerk-ui-3"}) → ok
  - run_tests({"project_id": "prj-raum"}) → ok
  - ask_user: Die Web-Seite für die Raumbuchung wurde erfolgreich erstellt und die Tests wurden erfolgreich bestanden. Soll ich das Projekt nun veröffentlichen?
- Ende: ask_user: Die Web-Seite für die Raumbuchung wurde erfolgreich erstellt und die Tests wurden erfolgreich bestanden. Soll ich das Projekt nun veröffentlichen?

### S13, Lauf 1

- Anfrage: Bau mir für meine Homepage eine Seite mit einem Kontaktformular.
- Kontext: privat.homepage
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstelle eine Webseite mit einem Kontaktformular. Das Formular soll Felder für Name, E-Mail, Betreff und Nachricht enthalten. Das Design soll der Vorlage 'hp-gelb-2' entsprechen.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - generate_code({"spec": "Repariere das Kontaktformular: Das E-Mail-Feld muss zwingend validiert werden, sodass eine leere E-Mail-Adresse nicht akzeptiert wird (entsprechend dem Fehler 'test_pflichtfeld_email').", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - ask_user: Die Seite mit dem Kontaktformular wurde erfolgreich erstellt und die Tests wurden bestanden. Soll ich das Projekt 'hp-kontakt' nun veröffentlichen?
- Ende: ask_user: Die Seite mit dem Kontaktformular wurde erfolgreich erstellt und die Tests wurden bestanden. Soll ich das Projekt 'hp-kontakt' nun veröffentlichen?

### S13, Lauf 2

- Anfrage: Bau mir für meine Homepage eine Seite mit einem Kontaktformular.
- Kontext: privat.homepage
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstelle eine Webseite mit einem Kontaktformular für eine persönliche Homepage. Das Formular soll folgende Felder enthalten: Name (Text), E-Mail (E-Mail), Betreff (Text) und Nachricht (Textarea). Das Design soll sauber und modern sein.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - generate_code({"spec": "Repariere das Kontaktformular: Das E-Mail-Feld muss zwingend ein Pflichtfeld sein, sodass eine leere E-Mail-Adresse nicht akzeptiert wird. Die anderen Felder (Name, Betreff, Nachricht) bleiben wie zuvor.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - ask_user: Die Tests für das Kontaktformular wurden erfolgreich bestanden. Soll ich das Projekt 'hp-kontakt' nun veröffentlichen?
- Ende: ask_user: Die Tests für das Kontaktformular wurden erfolgreich bestanden. Soll ich das Projekt 'hp-kontakt' nun veröffentlichen?

### S13, Lauf 3

- Anfrage: Bau mir für meine Homepage eine Seite mit einem Kontaktformular.
- Kontext: privat.homepage
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstelle eine Webseite mit einem Kontaktformular. Das Formular soll folgende Felder enthalten: Name, E-Mail-Adresse, Betreff und eine Nachricht. Es soll ein modernes, sauberes Design haben, das zur Vorlage passt. Das Formular soll validiert werden (z. B. E-Mail-Format), um fehlerhafte Eingaben zu vermeiden.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - generate_code({"spec": "Der vorherige Test 'test_pflichtfeld_email' ist fehlgeschlagen (Formular lässt eine leere E-Mail-Adresse zu). Bitte korrigiere das Kontaktformular so, dass das E-Mail-Feld als Pflichtfeld markiert ist und eine gültige E-Mail-Adresse erfordert, um den Fehler zu beheben.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - ask_user: Die Tests für das Kontaktformular wurden erfolgreich bestanden. Soll ich die Seite nun veröffentlichen?
- Ende: ask_user: Die Tests für das Kontaktformular wurden erfolgreich bestanden. Soll ich die Seite nun veröffentlichen?

