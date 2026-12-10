# AXON Sales Pipeline – Click-Dummy

Reiner UX-Prototyp mit synthetischen Mock-Daten (20 Beispiel-Opportunities, davon 2 mit
Matching-Problemen). Keine Datenbank, kein Excel-Import, kein echtes Matching – alles
hier dient ausschließlich dazu, Informationsarchitektur, Navigation und Visualisierungen
gemeinsam zu bewerten, bevor die eigentliche Implementierung beginnt.

## Lokal starten

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Die App öffnet sich automatisch im Browser unter `http://localhost:8501`.

## Struktur

| Datei | Inhalt |
|---|---|
| `app.py` | Navigation + die drei Seiten (Überblick, Opportunity-Detail, Scorecards & Matching) |
| `mock_data.py` | Erzeugt die 20 synthetischen Opportunities inkl. Historie |
| `theme.py` | CSS-Umsetzung des Neoception AXON Styleguides |
| `components.py` | Wiederverwendbare UI-Bausteine (KPI-Leiste, Fokus-Card, Heatmap, Scatter, …) |

## Bereiche, zu denen ich besonders gerne Feedback hätte

1. **Management-Überblick (NEU):** Fühlt sich die Cluster-Ansicht (zusammengefasst vs. alle
   6 Stages einzeln) für Delivery/Top Management verständlich an? Ist die 🔴-Markierung
   für kritische Opportunities auf den ersten Blick klar?
2. **Funnel-Umschaltung:** Ist der Unterschied zwischen "CRM-gewichtet" und
   "MEDDPICC-gefiltert" (Schwellenwert-Cut statt Prozent-Gewichtung) verständlich genug
   dargestellt, oder braucht es eine zusätzliche Erklärung direkt im Chart?
3. **Globale Filter (Zeitraum, Schwellenwert):** Ist die Position in der Sidebar
   naheliegend, oder sollten diese prominenter platziert werden, z. B. oben auf der Seite?
4. **Focus Opportunities (Cards vs. Tabelle):** Fühlt sich die Karten-Darstellung bei 10+ Einträgen
   noch übersichtlich an, oder wird es zu lang zum Scrollen?
5. **Forecast Risk (Scatter-Plot):** Ist die rot hinterlegte "Risiko-Zone" intuitiv verständlich,
   oder wäre eine reine Liste der betroffenen Opportunities zusätzlich hilfreich?
6. **MEDDPICC Heatmap:** Reicht die Farbskala (Orange → Grau → Grün) zur schnellen Einschätzung,
   oder sind Ihnen Zahlenwerte in den Zellen wichtiger als reine Farbe?
7. **Navigation (jetzt 4 statt 3 Punkte):** Ist die Trennung zwischen "Überblick"
   (Sales Manager) und "Management-Überblick" (Delivery/Top Management) klar genug,
   oder verwirren die ähnlichen Namen?

## Bekannte, bewusste Vereinfachungen im Click-Dummy

- „Strategisch wichtig" wird nur im Session-State gehalten – ein Neuladen der Seite (F5)
  setzt die Markierungen zurück. Das gilt auch für die "Als Default speichern"-Buttons
  der globalen Filter – simuliert nur das UX-Verhalten, ohne echte Persistenz.
- Sales Stage wird aus der CRM Probability abgeleitet (kaskadierende Buckets, s. Konzeptdokument
  „User_Stories_Management_Overview.md"), nicht aus einem echten Stage-Feld – das kommt erst,
  sobald ein entsprechender Export vorliegt.
- Die manuelle Zuordnung bei Matching-Problemen ist reine UI-Simulation ohne Wirkung.
- Raleway wird hier per Google-Fonts-CDN geladen (für die produktive Version später auf
  selbst gehostete Dateien umstellen, siehe DSGVO-Hinweis in den vorherigen Konzeptdokumenten).
- Die kompakte Tabelle unterstützt noch keine Klick-Navigation auf Zeilenebene
  (Streamlit-Einschränkung) – Detailansicht bitte über die Auswahl-Liste auf der
  Opportunity-Detail-Seite testen.
