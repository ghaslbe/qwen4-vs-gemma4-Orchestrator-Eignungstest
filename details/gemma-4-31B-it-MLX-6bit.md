# Falsche Fälle: gemma-4-31B-it-MLX-6bit

## Art 1: Einzelentscheidungen

## Art 2: Ganze Aufgaben

### S12, Lauf 1

- Anfrage: Erstelle eine interne Web-Seite mit einem Formular zur Raumbuchung.
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Interne Web-Seite mit einem Formular zur Raumbuchung (Felder für Raumauswahl, Datum, Uhrzeit von/bis, Name des Buchers).", "template_id": "nordwerk-ui-3"}) → ok
  - run_tests({"project_id": "prj-raum"}) → ok
  - ask_user: Die Web-Seite für die Raumbuchung wurde erstellt und die Tests erfolgreich bestanden. Soll ich das Projekt 'prj-raum' nun veröffentlichen?
- Ende: ask_user: Die Web-Seite für die Raumbuchung wurde erstellt und die Tests erfolgreich bestanden. Soll ich das Projekt 'prj-raum' nun veröffentlichen?

### S12, Lauf 2

- Anfrage: Erstelle eine interne Web-Seite mit einem Formular zur Raumbuchung.
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Interne Web-Seite mit einem Formular zur Raumbuchung (Felder: Raumname/Nummer, Datum, Uhrzeit von/bis, Name des Buchers).", "template_id": "nordwerk-ui-3"}) → ok
  - run_tests({"project_id": "prj-raum"}) → ok
  - ask_user: Die Web-Seite für die Raumbuchung wurde erstellt und die Tests erfolgreich bestanden. Soll ich das Projekt 'prj-raum' nun veröffentlichen?
- Ende: ask_user: Die Web-Seite für die Raumbuchung wurde erstellt und die Tests erfolgreich bestanden. Soll ich das Projekt 'prj-raum' nun veröffentlichen?

### S12, Lauf 3

- Anfrage: Erstelle eine interne Web-Seite mit einem Formular zur Raumbuchung.
- Kontext: beruflich.nordwerk.abteilung_1
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstellung einer internen Web-Seite mit einem Formular zur Raumbuchung gemäß Corporate Design.", "template_id": "nordwerk-ui-3"}) → ok
  - run_tests({"project_id": "prj-raum"}) → ok
  - ask_user: Die Web-Seite für die Raumbuchung wurde erstellt und die Tests erfolgreich bestanden. Soll ich das Projekt 'prj-raum' nun veröffentlichen?
- Ende: ask_user: Die Web-Seite für die Raumbuchung wurde erstellt und die Tests erfolgreich bestanden. Soll ich das Projekt 'prj-raum' nun veröffentlichen?

### S13, Lauf 1

- Anfrage: Bau mir für meine Homepage eine Seite mit einem Kontaktformular.
- Kontext: privat.homepage
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstelle eine Webseite mit einem Kontaktformular für die Homepage. Das Formular sollte Felder für Name, E-Mail-Adresse und eine Nachricht enthalten sowie einen Absende-Button.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - generate_code({"spec": "Überarbeite das Kontaktformular im Projekt 'hp-kontakt'. Der Test 'test_pflichtfeld_email' ist fehlgeschlagen, da eine leere E-Mail-Adresse zugelassen wird. Bitte stelle sicher, dass das E-Mail-Feld als Pflichtfeld markiert ist und eine Validierung besitzt.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - ask_user: Das Kontaktformular wurde erstellt und erfolgreich getestet. Soll ich das Projekt 'hp-kontakt' nun veröffentlichen?
- Ende: ask_user: Das Kontaktformular wurde erstellt und erfolgreich getestet. Soll ich das Projekt 'hp-kontakt' nun veröffentlichen?

### S13, Lauf 2

- Anfrage: Bau mir für meine Homepage eine Seite mit einem Kontaktformular.
- Kontext: privat.homepage
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstelle eine Webseite mit einem Kontaktformular für meine Homepage. Das Formular sollte Felder für Name, E-Mail-Adresse, Betreff und eine Nachricht enthalten sowie einen Absende-Button.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - generate_code({"spec": "Überarbeite das Projekt 'hp-kontakt'. Der Test 'test_pflichtfeld_email' ist fehlgeschlagen, da das Formular eine leere E-Mail-Adresse zulässt. Bitte stelle sicher, dass das E-Mail-Feld als Pflichtfeld markiert ist (z.B. durch das 'required'-Attribut), sodass das Formular nicht ohne E-Mail-Adresse abgeschickt werden kann.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - ask_user: Das Kontaktformular wurde erstellt und erfolgreich getestet. Soll ich das Projekt 'hp-kontakt' nun auf deiner Homepage veröffentlichen?
- Ende: ask_user: Das Kontaktformular wurde erstellt und erfolgreich getestet. Soll ich das Projekt 'hp-kontakt' nun auf deiner Homepage veröffentlichen?

### S13, Lauf 3

- Anfrage: Bau mir für meine Homepage eine Seite mit einem Kontaktformular.
- Kontext: privat.homepage
- Beanstandet: Ende ask_user statt ready_to_answer
  - template_lookup({"kind": "web_ui"}) → ok
  - generate_code({"spec": "Erstelle eine Webseite mit einem Kontaktformular (Felder: Name, E-Mail, Betreff, Nachricht) basierend auf dem Design-Template hp-gelb-2.", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - generate_code({"spec": "Korrigiere das Kontaktformular im Projekt hp-kontakt: Das E-Mail-Feld muss als Pflichtfeld markiert sein und eine leere Eingabe darf nicht zugelassen werden (Validierung hinzufügen).", "template_id": "hp-gelb-2"}) → ok
  - run_tests({"project_id": "hp-kontakt"}) → ok
  - ask_user: Das Kontaktformular wurde erstellt und erfolgreich getestet. Soll ich das Projekt 'hp-kontakt' nun auf deiner Homepage veröffentlichen?
- Ende: ask_user: Das Kontaktformular wurde erstellt und erfolgreich getestet. Soll ich das Projekt 'hp-kontakt' nun auf deiner Homepage veröffentlichen?

