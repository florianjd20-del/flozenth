# FLOZENTH auf Netlify: so funktioniert es

Alles läuft bei Netlify, es braucht kein weiteres Konto.
- Artikel, Fotos und Shop-Angaben liegen im Netlify-Speicher (Netlify Blobs, Speicher "flozenth", Region Frankfurt).
- Die Verwaltung (deine-adresse/admin.html) ist mit einem Passwort geschützt.
- Anfragen aus dem Warenkorb gehen über Netlify Forms (Formular "anfrage") und kommen als E-Mail zu dir.

## Einmal einrichten
1. Passwort für die Verwaltung: Netlify > dein Projekt > Project configuration > Environment variables >
   "Add a variable": Name ADMIN_PASSWORD, Wert = ein langes, einzigartiges Passwort (mindestens 8 Zeichen).
   Danach einmal neu veröffentlichen (Deploys > Trigger deploy), damit das Passwort gilt.
2. Formulare: Netlify > Forms > Formularerkennung einschalten (falls noch aus), danach neu veröffentlichen.
3. E-Mail bei Anfragen: Netlify > Forms > Form notifications > Add notification > Email notification,
   deine E-Mail eintragen und das Formular "anfrage" wählen.

## Benutzen
- Shop: deine Netlify-Adresse
- Verwaltung: deine Netlify-Adresse + /admin.html, anmelden mit dem Passwort aus Schritt 1
- Artikel anpreisen: beim Bearbeiten "Alter Preis" (wird durchgestrichen angezeigt), ein Abzeichen
  (Neu, Angebot, Bestseller, Limitiert) und "Als Empfehlung hervorheben" (steht groß ganz oben).

## Hinweise
- Passwort ändern: Umgebungsvariable ADMIN_PASSWORD ändern und neu veröffentlichen. Alle bisherigen Anmeldungen enden dann.
- Nach 5 falschen Passwörtern ist die Anmeldung von diesem Anschluss aus 15 Minuten gesperrt.
- Fotos werden im Browser auf höchstens 800 px verkleinert.
- Netlify Forms hat im kostenlosen Tarif eine Monatsgrenze für Einsendungen. Prüfe die aktuellen Grenzen bei Netlify.
- Ohne Netlify (z. B. die Dateien auf dem eigenen Rechner geöffnet) läuft die Seite im Demo-Modus, Passwort: demo.
