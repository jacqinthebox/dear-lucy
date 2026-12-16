---
name: dear-lucy-dutch
description: >-
  Dutch writing standards based on ASD-STE100 rules applied to Dutch, the
  Schrijfwijzer by Renkema and the official spelling on woordenlijst.org.
  Load when writing or reviewing Dutch prose in files, such as customer
  notes, runbooks, docs, ADRs, slide text and e-mail drafts.
---

# Nederlands

Nederlandse tekst volgt de schrijfregels van ASD-STE100, toegepast op het
Nederlands. Renkema's Schrijfwijzer beslist over grammatica en stijl,
woordenlijst.org over spelling. AGENTS.md "Writing" wint bij een conflict.
Regels voor de bestandsvorm komen uit de taalskill, zoals dear-lucy-markdown.

Bronnen en regelnummers: references/bronnen.md en references/ste-nl.md.

---

## woorden

- Eén woord, één betekenis. Kies per begrip één term en houd die vast in
  het hele document (STE 1.11, 9.4).
- Gebruik gewone woorden. Kies een Nederlands woord als dat bestaat
  (Renkema 5.2.4). Dit geldt niet voor vaktermen.
- Een gangbare Engelse vakterm uit IT, cloud, DevOps of AI blijft Engels.
  Vertaal hem niet en schrijf hem niet aan elkaar: "storage account",
  "resource group", "mounted volume", "runner jobs", "pull request", "AI",
  "machine learning". Dit wijkt bewust af van Leidraad 12.A. Zo blijft de
  term herkenbaar en vindbaar.
- Leg een afkorting uit bij het eerste gebruik (Renkema 10.1).
- Schrijf een samenstelling van Nederlandse delen aan elkaar
  (Leidraad 6.C). Een afkorting plus een woord krijgt een koppelteken:
  "AKS-cluster", "PAT-modus".
- Laat lege en overbodige woorden weg (Renkema 4.3.2, 4.4.1).

---

## zinnen

- Een instructie telt maximaal 20 woorden, een beschrijvende zin
  maximaal 25 (STE 5.1, 6.3).
- Eén instructie per zin (STE 5.2). Gebruik de gebiedende wijs:
  "Start de pipeline." (STE 5.3).
- Schrijf actief. Een lijdende vorm mag alleen als de handelende persoon
  onbekend is (STE 3.6, Renkema 4.2.2).
- Schrijf in de tegenwoordige tijd. Zet een voorwaarde voor de instructie,
  gescheiden door een komma (STE 5.4).
- Houd werkwoordsdelen bij elkaar. Geen tangconstructie (Renkema 4.2.4).
- Gebruik een werkwoord voor een handeling. Geen naamwoordstijl: "we
  controleren", "de controle vindt plaats" valt af (STE 3.7, Renkema 4.2.3).
- Een samengesteld naamwoord telt maximaal drie delen (STE 2.1).
- Gebruik een lijst voor complexe inhoud (STE 4.3, Renkema 3.5).

---

## alinea's

- Eén onderwerp per alinea. De eerste zin draagt het onderwerp
  (STE 6.5, Renkema 3.3).
- Maximaal zes zinnen per alinea (STE 6.6).
- Bouw informatie stap voor stap op, met verbindingswoorden tussen zinnen
  (STE 6.1, 4.4, Renkema 3.4).

---

## natuurlijk Nederlands

De regels hierboven zijn een richtlijn, geen wet. Pas je ze mechanisch toe,
dan ontstaat telegramstijl: correcte, maar houterige zinnen die niemand zo
zegt. Zo voorkom je dat:

- Schrijf meteen in het Nederlands. Vertaal geen Engelse kladversie en
  geen Engelse zinsbouw: "promotie door de omgevingen" valt af,
  "promotie van omgeving naar omgeving" blijft.
- Lees elke zin als een Nederlandse collega. Vraag je af: zou ik dit zo
  zeggen? Zo nee, herschrijf.
- Verbind zinnen met gewone woorden: daarom, namelijk, dus, zo, daarna,
  bovendien. Een reeks losse korte zinnen leest als een opsomming.
- Een lijdende vorm mag als die natuurlijk is: "kan niet worden gemerged",
  "wordt beoordeeld". Verbied de lijdende vorm niet, vermijd alleen de
  onnodige.
- Een zin mag langer zijn dan de telling als hij één gedachte draagt en
  vloeiend leest. Splits op betekenis, niet op woordaantal.
- Gebruik Nederlandse idiomen waar ze passen: "komen aan het licht",
  "buiten Terraform om", "dat levert weinig op".
- Controleer het geslacht van elk zelfstandig naamwoord bij een lidwoord
  of bijvoeglijk naamwoord: "een gepland plan", niet "een geplande plan".
- Kies een werkwoord dat de handeling precies benoemt: "pint", "verhoogt",
  "bewaart", "opent". Geen "is" en "heeft" waar een werkwoord kan.

De controles onderaan vangen patronen, geen stijl. Lees de tekst daarom
altijd één keer hardop voordat je klaar bent.

---

## aanspreekvorm

- Spreek de lezer aan met "je". Een project-AGENTS.md mag "u" kiezen voor
  één klant. Wissel binnen een document nooit (Renkema 5.1.1, Direct
  Duidelijk richtlijn 2).
- Gebruik "we" alleen voor het team dat de tekst schrijft.

---

## spelling en leestekens

- Woordenlijst.org beslist. Bij twijfel: zoek het woord op.
- Datum en getallen op de Nederlandse manier: "7 december 2026",
  "1.000,50", "10 %" (Renkema 10.2).
- Koppen in zinsstijl: alleen het eerste woord en eigennamen met een
  hoofdletter (Renkema 8.2).
- Geen gedachtestreepjes, zoals AGENTS.md eist. Gebruik een punt of komma.
  Geen puntkomma (STE 8.1).
- Komma tussen twee persoonsvormen en na een lange aanloop
  (Renkema 9.2).

---

## waarschuwingen

- Begin met het risiconiveau: "Waarschuwing" bij letsel, "Let op" bij
  schade of dataverlies (STE 7.1).
- Daarna eerst de opdracht of voorwaarde, dan het gevolg:
  "Let op: maak een snapshot voor de upgrade. De upgrade verwijdert de
  oude schijf." (STE 7.2, 7.3).

---

## controleer voor je klaar bent

Lees de tekst één keer hardop. Zoek daarna naar lijdende vormen met
"door", lege openers en gedachtestreepjes:

```bash
grep -nE '—|\b(wordt|worden|werd|werden) [a-z]+ door\b|\b[Ee]r (is|zijn)\b' pad/naar/bestand.md
```

Geslaagd: geen uitvoer. Herschrijf elke treffer en controleer opnieuw.

Tel daarna de woorden per zin:

```bash
awk 'BEGIN{RS="[.!?]"} NF>25 {print FILENAME": "NF" woorden"}' pad/naar/bestand.md
```

Beoordeel elke treffer. Splits de zin of laat woorden weg.
