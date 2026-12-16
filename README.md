# ecommerce-profit-engine

Eine Python-ETL-Pipeline, die Rohdaten-Exporte aus meinem Online-Handel bereinigt, zusammenführt, in eine SQLite-Datenbank lädt und den **tatsächlichen Gewinn pro Bestellung** berechnet. Die Ergebnisse visualisiert ein Power-BI-Dashboard.

![Power-BI-Dashboard](docs/dashboard.png)

## Problem

Ich betreibe einen kleinen Online-Handel auf eBay (483 Bestellungen von Juni bis November 2026). Mein Einkaufstool zeigt mir einen Gewinn pro Bestellung an, aber der stimmt nicht: Anzeigengebühren, Rückerstattungen und Kontogebühren erscheinen im eBay-Transaktionsbericht erst später oder in separaten Zeilen und fehlen in dieser Rechnung.

## Lösung

Die Pipeline liest zwei Rohdaten-Exporte ein und führt sie über die Bestellnummer zusammen:

| Quelle | Inhalt |
| --- | --- |
| eBay-Transaktionsbericht (CSV) | Verkäufe, Provisionen, Anzeigengebühren, Rückerstattungen, Kontogebühren |
| EcomSniper-Export (CSV, mehrere Seiten) | Einkaufspreis pro Bestellung |

**Ablauf (Extract → Transform → Load):**

1. **Extract:** Rohe CSV-Dateien laden, alle Werte zunächst als Text
2. **Transform:**
   - Beträge in `Decimal` umwandeln (kein `float`, damit keine Rundungsfehler entstehen)
   - Datumsangaben vereinheitlichen (deutsches und englisches Format)
   - Zeilen nach Typ trennen und pro Bestellnummer zusammenfassen
   - Anzeigengebühren und Rückerstattungen **vor** dem Join aggregieren, damit sich keine Beträge verdoppeln
   - Mehrere überlappende Exporte zusammenführen, bei Duplikaten gewinnt die neueste Version
   - Gewinn pro Bestellung berechnen, voll erstattete Bestellungen erkennen
3. **Load:** Import in eine SQLite-Datenbank (SQLAlchemy) in **einer Transaktion**:
   - Bestellungen per **Upsert** über die Bestellnummer (neue anlegen, bestehende aktualisieren)
   - Artikel und Kontogebühren werden pro Import vollständig neu geschrieben
   - jeder Lauf wird im Import-Protokoll festgehalten (neu / aktualisiert)
   - personenbezogene Spalten (Käufername, Adresse) werden gar nicht erst gespeichert
4. **Export:** Die Tabellen werden aus der Datenbank als CSV für Power BI exportiert, zusammen mit einer vorberechneten Kostenstruktur für den Wasserfall.

## Dashboard

Das Dashboard zeigt Umsatz, echten Gewinn und Marge, die Kostenstruktur vom Umsatz bis zum Gewinn, den Gewinn pro Monat, die profitabelsten Artikel und den Status der Datenqualität.

**Ergebnis (Juni–November 2026):** Von 11.422,92 € Umsatz bleiben nach Einkauf, eBay-Provision, Werbung, Erstattungen und Kontogebühren **1.463,94 € echter Gewinn (12,8 % Marge)**. Der größte Kostenblock ist der Einkauf mit gut der Hälfte des Umsatzes.

**Erkenntnis:** Der Gewinn pro Monat ist gestiegen, die Marge aber von rund 26 % auf rund 14 % gefallen. Die Ursache steckt in den Daten: Als privater Verkäufer fielen keine Verkaufsgebühren an, nach dem Wechsel zum gewerblichen Konto schon.

Die Datenqualitäts-Kacheln prüfen sich selbst (DAX-Measures): Import vollständig, keine doppelten Bestellungen, Summe des Wasserfalls gleich echtem Gewinn. Schlägt eine Prüfung fehl, springt sie auf ✗.

## Datenqualität

Der größte Teil der Arbeit steckte in der Datenqualität. Einige Funde:

- **Unsichtbares Leerzeichen:** Die Gebührenkategorie `"Gebühr für Basis-Anzeigen "` endete im Export mit einem Leerzeichen. Dadurch wurden zunächst alle Anzeigengebühren als 0 erkannt. Gefunden mit `repr()`, behoben mit `.str.strip()`.
- **Veraltete Exporte:** Eine Abweichung von 123 € entstand, weil ein Export vor dem Eintragen der Einkaufspreise gezogen wurde.
- **Leer ist nicht 0:** Fehlende Werte werden bewusst als `None` gespeichert statt als `0`. Eine Bestellung ohne Einkaufspreis bekommt die Markierung `missing_cogs`, statt mit einem falschen Gewinn mitgezählt zu werden.
- **Voll erstattete Bestellungen:** 15 Bestellungen ohne Einkaufspreis waren komplett erstattet (Stornos bzw. Rücksendung mit Erstattung des Einkaufs). Sie werden erkannt und mit 0 € Einkauf angesetzt. Die Annahme habe ich an allen 15 Fällen einzeln geprüft.
- **Manuelle Einträge:** Cashback war in vier verschiedenen Schreibweisen notiert (`cb 30`, `20 cb`, `5,72 cashback` …). Der Parser erkennt alle und markiert sie.
- **Bug beim zweiten Import:** Der erste Import lief fehlerfrei, der zweite brach mit `NOT NULL constraint failed` ab. Ursache: Nach dem Left Join war die Cashback-Markierung bei Bestellungen ohne Einkaufsdaten leer. Beim Einfügen hatte ein Standardwert das verdeckt, beim Aktualisieren nicht. Behoben an der Quelle, abgesichert mit einem Regressionstest.
- **Abgleich gegen die Rohsummen:** Zwischensumme + Gebühren = Netto bei allen 483 Bestellungen des eBay-Berichts, ohne Abweichung.

## Projektstruktur

```
src/
  parsing.py              Hilfsfunktionen: Beträge und Datumsangaben umwandeln
  ebay_parser.py          eBay-Transaktionsbericht → Bestellungen, Artikel, Kontogebühren
  ecomsniper_parser.py    EcomSniper-Exporte → Einkaufspreise pro Bestellung
  profit.py               Zusammenführung beider Quellen und Gewinnberechnung
  database.py             Datenmodell (SQLAlchemy): Bestellungen, Artikel, Kontogebühren, Import-Protokoll
  loader.py               Import in SQLite (Upsert, eine Transaktion, Protokoll)
  export.py               CSV-Export und Kostenstruktur für Power BI
tests/                    pytest-Tests mit kleinen, erfundenen Testdaten
docs/                     Dashboard-Screenshot
data/raw/                 echte Exporte (nicht im Repository)
```

## Tests

67 automatisierte Tests mit pytest. Jede Funktion wurde test-first entwickelt: erst ein Test mit kleinen, erfundenen Daten, dann die Funktion. Die Datenbank-Tests laufen gegen eine SQLite-Datenbank im Arbeitsspeicher und prüfen unter anderem, dass ein doppelter Import keine Duplikate erzeugt.

```
pip install -r requirements.txt
python -m pytest
```

## Stand

- [x] eBay-Parser: 483 Bestellungen, 484 Artikel, 365 Kontogebühren
- [x] EcomSniper-Parser
- [x] Gewinnberechnung aus beiden Quellen, inklusive voll erstatteter Bestellungen
- [x] SQLite-Datenbank mit Upsert, einer Transaktion pro Import und Import-Protokoll
- [x] CSV-Export und Power-BI-Dashboard

## Nächste Schritte

- Ein Befehl für die ganze Pipeline (`main.py`)
- Datumstabelle in Power BI, damit alle Kennzahlen pro Monat filterbar sind (inklusive Kontogebühren)
- Power BI direkt an die SQLite-Datenbank anbinden
- Artikel per Upsert über die Transaktionsnummer statt vollständig neu schreiben
- Fixkosten (Software, Abos) erfassen, damit der Gewinn alle Kosten enthält
- Cashback als eigenen Posten erfassen

## Bekannte Grenzen

- Voll erstattete Bestellungen ohne Einkaufspreis werden mit 0 € Einkauf angesetzt.
- Artikel und Kontogebühren werden pro Import vollständig ersetzt. Deshalb immer den kompletten eBay-Bericht importieren.
- Kontogebühren haben im Dashboard noch keinen Monatsbezug. Die Monatsansicht zeigt daher den Gewinn vor Kontogebühren.
- Bei Kombi-Bestellungen zählt der Gewinn der Bestellung bei jedem enthaltenen Artikel (1 von 483 Bestellungen).
- Cashback wird aktuell nur markiert, nicht als eigener Betrag verbucht.
- Es wird immer nur ein vollständiger, aktueller Export-Satz geladen, weil alte Exporte bereits gelöschte Bestellungen enthalten können.
- Fixkosten wie Software-Abos sind noch nicht enthalten.

## Datenschutz

Echte Geschäftsdaten liegen nur lokal und sind über `.gitignore` ausgeschlossen (`data/raw/`, `data/export/`, `*.db`, `*.pbix`). In die Datenbank kommen nur die Spalten, die für die Analyse nötig sind, keine Käufernamen oder Adressen. Die Tests verwenden ausschließlich erfundene Werte.

## Tech-Stack

Python · pandas · SQLAlchemy · SQLite · pytest · Git · Power BI (DAX)
