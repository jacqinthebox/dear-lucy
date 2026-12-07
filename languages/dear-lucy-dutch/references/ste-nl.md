# STE-regels toegepast op het Nederlands

ASD-STE100 Issue 9 heeft 53 regels in negen secties, geschreven voor het
Engels. Deze tabel geeft per STE-regel de Nederlandse toepassing en de
plek in Renkema's Schrijfwijzer, zesde editie (2020). Regels die alleen
over het Engelse woordenboek gaan staan onder "niet overgenomen".

Elke STE-regel is gelezen in de PDF van Issue 9 op Zenodo. Elke
Renkema-verwijzing komt uit de inhoudsopgave van de zesde editie.

## overgenomen regels

- STE 1.11, Do not use different technical nouns for the same item. Nederlands:
  Eén term per begrip, in het hele document. Renkema 5.1.1, 6.4.3.
- STE 2.1, Multi-word nouns of no more than three words. Nederlands:
  Samenstelling van maximaal drie delen. Renkema 8.3.
- STE 3.2, Only infinitive, imperative, simple present, past, future.
  Nederlands: Tegenwoordige tijd, gebiedende wijs in instructies. Renkema 7.1.
- STE 3.4, No auxiliary verbs for complex constructions. Nederlands: Geen
  stapeling van hulpwerkwoorden ("zou kunnen worden"). Renkema 6.3.5.
- STE 3.6, Use the active voice. Nederlands: Actief. Lijdende vorm alleen bij
  onbekende handelende persoon. Renkema 4.2.2.
- STE 3.7, Use a verb to describe an action. Nederlands: Werkwoord in plaats van
  naamwoordstijl. Renkema 4.2.3.
- STE 4.1, Write short and clear sentences. Nederlands: Korte zinnen, geen lange
  aanloop. Renkema 4.2.1, 4.2.5.
- STE 4.3, Use a vertical list for complex texts. Nederlands: Opsomming voor
  complexe inhoud. Renkema 3.5.
- STE 4.4, Use connecting words. Nederlands: Verbindingswoorden tussen zinnen.
  Renkema 3.4.
- STE 5.1, Maximum 20 words in a procedure sentence. Nederlands: Instructie van
  maximaal 20 woorden. Renkema 4.2.1.
- STE 5.2, One instruction per sentence. Nederlands: Eén instructie per zin.
  Renkema 3.5.
- STE 5.3, Instructions in the imperative. Nederlands: Gebiedende wijs: "Start
  de pipeline.". Renkema 7.1.
- STE 5.4, Condition first, then the command, divided by a comma. Nederlands:
  "Als de build slaagt, start de release.". Renkema 9.2.
- STE 5.5, Notes give information, not instructions. Nederlands: Een opmerking
  bevat geen opdracht. Renkema 3.5.
- STE 6.1, Give information gradually. Nederlands: Stap voor stap opbouwen.
  Renkema 3.2.
- STE 6.3, Maximum 25 words in a descriptive sentence. Nederlands: Beschrijvende
  zin van maximaal 25 woorden. Renkema 4.2.1.
- STE 6.5, One topic per paragraph. Nederlands: Eén onderwerp per alinea.
  Renkema 3.3.
- STE 6.6, No more than six sentences per paragraph. Nederlands: Maximaal zes
  zinnen per alinea. Renkema 3.3.
- STE 7.1, Identify the level of risk. Nederlands: "Waarschuwing" of "Let op"
  vooraan. Renkema 3.5.
- STE 7.2, Start with a command or condition. Nederlands: Eerst de opdracht, dan
  de uitleg. Renkema 4.2.5.
- STE 7.3, Explain the risk or result. Nederlands: Daarna het gevolg in één zin.
  Renkema 4.3.1.
- STE 8.1, All punctuation marks but the semicolon. Nederlands: Geen puntkomma.
  Komma volgens Renkema. Renkema 9.2, 9.3.
- STE 8.2, Hyphens connect related words. Nederlands: Koppelteken alleen volgens
  de Leidraad. Renkema 8.3.
- STE 9.4, Consistent style. Nederlands: Eenheid van stijl en perspectief.
  Renkema 5.1.
- STE GR-5, False friends. Nederlands: Geen leenvertalingen en Nederengels.
  Renkema 5.2.4, 5.2.5.
- STE GR-7, Inclusive language. Nederlands: Neutrale aanduidingen van personen.
  Renkema 4.5.7.

## niet overgenomen

- STE 1.1 t/m 1.10, 1.12 t/m 1.14: Gaan over het Engelse STE-woordenboek en
  Amerikaanse spelling. Het Nederlands heeft geen goedgekeurde woordenlijst in
  die zin. Woordenlijst.org regelt de spelling, een projectwoordenlijst de
  termen.
- STE 2.2: Verkorting van lange Engelse naamwoordgroepen. In het Nederlands lost
  aaneenschrijven dit op, behalve bij Engelse vaktermen.
- STE 3.1, 3.3, 3.5: Engelse werkwoordsvormen en de "-ing"-vorm.
- STE 4.2: Engelse samentrekkingen ("don't"). Het Nederlands kent die niet.
- STE 4.5: Engelse lidwoorden. Het Nederlands laat het lidwoord in instructies
  zelden weg.
- STE 8.3 t/m 8.7: Telregels voor woorden tussen haakjes, getallen en eenheden.
  De awk-controle in SKILL.md telt eenvoudig per spatie.
- STE 9.1 t/m 9.3: Herformuleren rond niet-goedgekeurde Engelse woorden en
  phrasal verbs.
- STE GR-1 t/m GR-4, GR-6, GR-8: Engelse grammatica: "that", "with", "this",
  Latijnse afkortingen, bezitsvorm.

## voorbeelden

- Fout: De deployment wordt door de pipeline uitgevoerd nadat de tests zijn
  geslaagd. Goed: Als de tests slagen, voert de pipeline de deployment uit. (STE
  3.6, 5.4).
- Fout: Er vindt een controle van de configuratie plaats. Goed: We controleren
  de configuratie. (STE 3.7).
- Fout: Verwijder de oude node pool en maak een nieuwe aan met de juiste
  VM-grootte. Goed: Verwijder de oude nodepool. Maak een nieuwe aan met de
  juiste VM-grootte. (STE 5.2).
- Fout: De pipeline heeft, nadat de goedkeuring door de reviewer was gegeven, de
  release gestart. Goed: Na goedkeuring door de reviewer startte de pipeline de
  release. (Renkema 4.2.4).
- Fout: Let op dat je een snapshot maakt. Goed: Let op: maak een snapshot voor
  de upgrade. De upgrade verwijdert de oude schijf. (STE 7.1 t/m 7.3).
