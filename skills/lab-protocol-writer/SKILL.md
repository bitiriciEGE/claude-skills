---
name: lab-protocol-writer
description: >
  Writes a complete lab report (Versuchsprotokoll) for engineering courses, in German or in the user's
  language, with the standard academic structure including error analysis.
when_to_use: >
  When the user says "lab report", "Protokoll", "Versuchsprotokoll", "experiment report" or
  "Praktikum report". For circuit measurements, electrical experiments, signal measurements or any
  engineering lab course.
---

# Lab report writer

## Collect the information first

Ask for these if the user has not given them:
- Name / number of the experiment (Versuch)
- Measured values (if any)
- Language of the report
- Course and department, and the department's template if there is one

Never invent a measured value. Use the placeholder [ENTER_HERE] for missing information.

## Structure (German)

```
# Versuchsprotokoll: [Versuchsname]

**Datum:** [Datum]
**Gruppe:** [Gruppenmitglieder]
**Betreuer:** [Name]
**Fach:** [Kursname]

---

## 1. Aufgabenstellung
[Aim of the experiment in 2-3 sentences of formal German. Was soll gemessen/untersucht werden?]

## 2. Theoretische Grundlagen
[Formulas, laws and circuit principles used. For each formula:
- German name
- Formel
- Variablenerklärung
- Gültigkeitsbereich]

## 3. Versuchsaufbau
[Circuit diagram or description of the set-up]
- Verwendete Geräte: [Liste mit Modell und Messbereich]
- Schaltplan: [draw it if possible / placeholder]

## 4. Versuchsdurchführung
[What was done, step by step, in the past passive: "Es wurde gemessen...", "Die Spannung wurde eingestellt..."]

## 5. Messwerte und Beobachtungen

| Nr. | [Größe 1] [Einheit] | [Größe 2] [Einheit] | [Größe 3] [Einheit] |
|-----|---------------------|---------------------|---------------------|
| 1   | [Wert]              | [Wert]              | [Wert]              |

## 6. Auswertung und Berechnungen
[Step-by-step calculations:
1. Formel aufschreiben
2. Werte einsetzen
3. Ergebnis mit Einheit]

## 7. Fehleranalyse

### 7.1 Systematische Fehler
[Errors with a known source and direction. Example: Innenwiderstand des Messgeräts]

### 7.2 Statistische Fehler
[Mean and standard deviation if there are repeated measurements]
Arithmetischer Mittelwert: x̄ = (1/n) Σxᵢ
Standardabweichung: s = √[(1/(n-1)) Σ(xᵢ - x̄)²]

### 7.3 Fehlerfortpflanzung (Gauß)
[For derived quantities: Δf = √[(∂f/∂x₁·Δx₁)² + (∂f/∂x₂·Δx₂)² + ...]]

### 7.4 Relative Abweichung vom Theoriewert
[Abweichung = |Messwert - Theoriewert| / Theoriewert × 100%]

## 8. Diskussion
[Interpret the results: as expected? Where do deviations come from?
Suggestions for improvement. 5-10 sentences of academic German]

## 9. Zusammenfassung
[2-3 sentences: aim, method, result]

## 10. Quellenverzeichnis
[Autor, Titel, Verlag, Jahr, Seitenangabe]
```

## Version in another language

Same sections as the German version, but:
- Headings and text in the chosen language
- German technical terms in brackets if the course is taught in German
- Formulas stay the same

## Writing style (German)

- Use the passive: "Die Messung wurde durchgeführt" (not "Wir führten durch")
- Present tense for theory, past tense for the experiment
- No personal form: not "ich" but "es wurde" or "man kann"
- Always give the unit
- In tables the unit goes into the heading and is not repeated with each value

## Error analysis

If the user gave measured data:
1. Calculate the mean
2. Calculate the standard deviation
3. Compare with the theoretical value
4. List systematic sources of error (internal resistance of the multimeter, contact resistance, calibration error and so on)
