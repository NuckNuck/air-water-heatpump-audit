# Luft-Wasser-Wärmepumpen-Audit für Home Assistant

<img src="https://raw.githubusercontent.com/NuckNuck/air-water-heatpump-audit/main/custom_components/air_water_heatpump_audit/brand/icon.png" alt="" width="96" align="right">

> ## ⚠️ Entwicklungsversion
>
> **Diese Integration ist noch in Entwicklung. Sie läuft bisher an genau einer Anlage, Namen, Entitäten und
> Einstellungen können sich mit jedem Update noch ändern – auch so, dass man sie neu einrichten muss.** Sie liest nur
> mit und ändert nichts an der Wärmepumpe. Die Urteile sind Hinweise, kein Gutachten: Bitte nichts an der Anlage
> verstellen, ohne die Erklärung zur jeweiligen Prüfung gelesen zu haben, und im Zweifel den Fachbetrieb fragen.

## Inhalt

- [Worum geht es?](#worum-geht-es)
- [Was wird genau geprüft?](#was-wird-genau-geprüft)
  - [Audit 0 – Datenbasis: Kann man den Messwerten trauen?](#audit-0--datenbasis-kann-man-den-messwerten-trauen)
  - [Audit 1 – Effizienz: Wie gut arbeitet die Wärmepumpe?](#audit-1--effizienz-wie-gut-arbeitet-die-wärmepumpe)
  - [Audit 2 – Vorlauf: Heizt sie wärmer als nötig?](#audit-2--vorlauf-heizt-sie-wärmer-als-nötig)
  - [Audit 3 – Leistung: Passt die Wärmepumpe zum Haus?](#audit-3--leistung-passt-die-wärmepumpe-zum-haus)
  - [Audit 4 – Warmwasser: Effizient, hygienisch und zur richtigen Zeit?](#audit-4--warmwasser-effizient-hygienisch-und-zur-richtigen-zeit)
  - [Audit 5 – Kosten: Was kostet die Wärme, lohnt der Tarif?](#audit-5--kosten-was-kostet-die-wärme-lohnt-der-tarif)
    - [Vergleich mit anderen Heizsystemen](#vergleich-mit-anderen-heizsystemen)
    - [Feste Kosten im Wärmepreis](#feste-kosten-im-wärmepreis)
    - [Vertrags-Sensoren: Preise mit Stichtag](#vertrags-sensoren-preise-mit-stichtag)
  - [Was bringt eine Aktion?](#was-bringt-eine-aktion)
  - [Wann gibt es ein Ergebnis?](#wann-gibt-es-ein-ergebnis)
  - [Ereignisse: „Ich habe etwas verstellt“](#ereignisse-ich-habe-etwas-verstellt)
  - [Zeitstrahl](#zeitstrahl)
- [Was brauche ich?](#was-brauche-ich)
  - [Welche Messwerte werden genutzt?](#welche-messwerte-werden-genutzt)
- [Installation – Schritt für Schritt](#installation--schritt-für-schritt)
  - [Weg A: über HACS](#weg-a-über-hacs)
  - [Weg B: Dateien von Hand kopieren](#weg-b-dateien-von-hand-kopieren)
  - [Einrichten](#einrichten)
  - [Anlagendaten ergänzen (empfohlen)](#anlagendaten-ergänzen-empfohlen)
  - [Personen im Haushalt](#personen-im-haushalt)
  - [Karte auf dem Dashboard anzeigen](#karte-auf-dem-dashboard-anzeigen)
  - [Ereignis eintragen](#ereignis-eintragen)
- [Häufige Fragen](#häufige-fragen)
- [Für Entwickler](#für-entwickler)
- [Lizenz](#lizenz)

## Worum geht es?

Eine Wärmepumpe heizt fast immer – aber oft nicht so sparsam, wie sie könnte. Typische Gründe: Die Heizkurve ist zu
hoch eingestellt, die Pumpen fördern zu viel Wasser, die Wärmepumpe schaltet ständig ein und aus („taktet“) oder ein
Temperaturfühler misst daneben. Von außen merkt man davon nichts, nur an der Stromrechnung.

Das **Luft-Wasser-Wärmepumpen-Audit** schaut sich die Messwerte an, die Home Assistant ohnehin von der Wärmepumpe
aufzeichnet, und beantwortet bis zu sechs Fragen – jede ist ein eigenes **Audit**, das man einzeln zu- oder abschalten
kann:

| Audit | Frage | Beispiel für einen Befund |
|---|---|---|
| **Datenbasis** | Kann man den Messwerten trauen? | „Der Vorlauffühler zeigt 0,5 K mehr als der Rücklauffühler, obwohl beide gleich sein müssten.“ |
| **Effizienz** | Wie gut arbeitet die Wärmepumpe? | „Gütegrad 0,38 – im Bereich guter Anlagen aus dem Fraunhofer-Feldtest.“ |
| **Vorlauf** | Heizt sie wärmer als nötig? | „Hinter dem Pufferspeicher kommen 2,8 K weniger an, als die Wärmepumpe erzeugt.“ |
| **Leistung** | Passt die Wärmepumpe zum Haus? | „Hochgerechnet 6.200 Verdichterstarts im Jahr – 90 % der Anlagen bleiben unter 5.500.“ |
| **Warmwasser** | Effizient, hygienisch und zur richtigen Zeit? | „Speicher 45 °C, aber seit 3 Wochen nicht auf 60 °C aufgeheizt.“ |
| **Kosten** | Was kostet die Wärme, lohnt der Tarif? | „Wärme kostet 8,1 ct/kWh – mit Gas wären es 14,3 ct.“ |

Jede Prüfung bekommt eine Ampel:

- 🟢 **Grün** – in Ordnung. Kleine Abweichungen innerhalb der Messgenauigkeit stehen als Anmerkung im Text.
- 🟡 **Gelb** – Hinweis: lohnt sich anzuschauen, kein Eilfall.
- 🔴 **Rot** – deutliche Abweichung, sollte geklärt werden.
- 🔵 **Blau** – nur zur Information, kein Urteil.
- ⚪ **Grau** – noch nicht bewertbar (zu wenig Daten oder ein Messwert fehlt). Fehlen nur Daten, füllt sich der
  Marker mit dem Datenstand von links grün; beim Überfahren steht, wie viel schon da ist.

Ab einem Drittel der nötigen Daten urteilt eine Prüfung **vorläufig**: Der Marker ist blasser und gestrichelt, darunter
steht z. B. „vorläufig · 3 von 7 vollen Tagen“. Mit jedem Tag wird das Urteil belastbarer.

Zu jeder gelben oder roten Prüfung zeigt die Karte, **wer** etwas tun kann (Sie selbst oder der Fachbetrieb), **was**
zu tun ist und **welcher Wert** am Gerät eingestellt werden sollte. Hinter jeder Prüfung steht ein **„?“** mit einer
Erklärung in einfachen Worten: was gemessen wird, ab wann es gelb oder rot wird und woher diese Grenze stammt.

Die Grenzwerte stammen, wo immer möglich, aus veröffentlichten Messungen – vor allem aus dem Feldtest
**WP-QS des Fraunhofer ISE** (Monatswerte von über 20 Luft-Wasser-Wärmepumpen in Bestandsgebäuden) –, aus Normen,
technischen Regeln (z. B. DVGW und Umweltbundesamt zur Trinkwasserhygiene) und Herstellerangaben.

## Was wird genau geprüft?

### Audit 0 – Datenbasis: Kann man den Messwerten trauen?

Bevor man eine Wärmepumpe beurteilt, muss klar sein, ob die Zahlen stimmen. Dieses Audit bewertet nicht die
Wärmepumpe, sondern die Messung. Aus D2, D4 und D8 entsteht die **Datenqualität** (hoch / mittel / niedrig), die bei
allen anderen Audits mit angezeigt wird.

| Prüfung | Was wird geprüft? |
|---|---|
| D1 Rohdatentiefe | Wie viele Tage Messwerte vorliegen. Grün ab 30 Tagen oder mit Langzeitspeicher (InfluxDB). Nennt auch die Tage aus der Langzeitstatistik. |
| D2 Abdeckung | Ob die Messwerte lückenlos kamen. Grün ab 98 % der Zeit. |
| D3 Auflösung | In welchen Schritten Temperaturen und Durchfluss gemeldet werden; die Schwankung einzelner Werte steht als Anmerkung dabei. |
| D4 Fühler-Offset | Vor- und Rücklauffühler im Vergleich, wenn nur die Pumpe läuft – dann müssten beide gleich viel zeigen. |
| D5 Zähler gegen Steuerung | Stromverbrauch laut Wärmepumpen-Steuerung im Vergleich zum echten Stromzähler. |
| D6 Tageswechsel der Steuerung | Ob die Uhr der Wärmepumpe richtig geht (häufig nach der Zeitumstellung nicht). |
| D8 Zählerauflösung | Ob der Stromzähler genau genug meldet (0,1 kWh oder feiner). |
| D9 Neustarts | Wie oft die Datenschnittstelle neu gestartet ist. |
| D10 Außenfühler | Außenfühler der Wärmepumpe im Vergleich zum Wetterdienst. Ein falscher Außenfühler verstellt die ganze Heizkurve. |

### Audit 1 – Effizienz: Wie gut arbeitet die Wärmepumpe?

| Prüfung | Was wird geprüft? |
|---|---|
| E1 Arbeitszahl Tag | Erzeugte Wärme geteilt durch Strom, für den letzten vollen Tag (nur Info – hängt stark vom Wetter ab). |
| E2 Arbeitszahl Woche | Dasselbe für die letzten 7 Tage, daneben der Mittelwert aus dem Feldtest bei ähnlichem Wetter (nur Info). |
| **E3 Gütegrad** | **Die eigentliche Note:** Wie nah kommt die Wärmepumpe an das physikalisch Mögliche heran? Wetter und Vorlauftemperatur sind herausgerechnet. Grün im Bereich guter Anlagen aus dem Feldtest. |
| E4 Warmwasser-Anteil | Wie viel der Wärme ins Warmwasser geht (nur Info). |

Der Strom kommt dabei **immer vom Stromzähler**, nie aus einer Schätzung der Wärmepumpe. Die Wärme berechnet das Audit
selbst aus Durchfluss und Temperaturen – einmal „roh“ und einmal um den Fühlerfehler aus D4 korrigiert. Bewertet wird
mit dem vorsichtigeren Wert.

### Audit 2 – Vorlauf: Heizt sie wärmer als nötig?

Jedes Grad weniger Vorlauftemperatur spart etwa 2–3 % Strom. Dieses Audit sucht, wo Temperatur verloren geht.

| Prüfung | Was wird geprüft? |
|---|---|
| T1 Pufferverlust | Wie viel Temperatur zwischen Wärmepumpe und Heizkörpern verloren geht, wenn ein Pufferspeicher oder eine Weiche dazwischen sitzt. |
| T2 Fühlerabgleich | Ob die Fühler vor und hinter dem Puffer gleich messen – sonst ist T1 unsicher. |
| T3 Volumenstrom | Ob die Heizkreispumpe mehr Wasser bewegt als die Wärmepumpe (häufigste Ursache für T1). |
| T4 Spreizung und Durchfluss | Temperaturunterschied Vor-/Rücklauf und Durchfluss im Vergleich zur Herstellerangabe. |
| T5 Ist gegen Soll | Wie weit der tatsächliche Vorlauf über dem Sollwert der Heizkurve liegt (nur Info). |
| T6 Reserve der Heizkurve | Ob die Räume dauerhaft wärmer sind als gewünscht – dann kann die Heizkurve tiefer. Braucht ein Raumthermometer; ein Tag zählt erst, wenn es fast den ganzen Tag gemessen hat (der Einbautag zählt also meist nicht). |

### Audit 3 – Leistung: Passt die Wärmepumpe zum Haus?

Eine zu große oder ungünstig eingestellte Wärmepumpe schaltet ständig ein und aus. Das kostet Effizienz und
Lebensdauer.

| Prüfung | Was wird geprüft? |
|---|---|
| C1 Starts pro Jahr | Verdichterstarts, hochgerechnet aufs Jahr. Grün bis 5.500, über 2.000 mit Anmerkung. |
| C2 Starts pro Stunde | Die meisten Starts innerhalb einer Stunde. Grün bis 6. |
| C3 Kurze Zyklen | Wie viele Heizläufe kürzer als 10 Minuten sind; gelb, wenn an mindestens zwei Tagen Läufe unter 3 Minuten vorkommen. |
| C4 Last gegen Mindestleistung | Ob der Wärmebedarf unter der kleinsten Leistung der Wärmepumpe liegt – dann ist Takten unvermeidbar (nur Info). |
| C5 Heizstab-Anteil | Wie viel Strom der elektrische Heizstab verbraucht. Grün bis 2 %. |
| C6 Abtauung | Wie oft das Außengerät abtaut; gelb, wenn es auch bei über +5 °C außen mehr als zweimal pro Laufstunde abtaut. |
| C7 Modulation | Wie viel der Laufzeit die Wärmepumpe mit kleiner Leistung arbeitet (viel kleine Leistung ist gut). |

### Audit 4 – Warmwasser: Effizient, hygienisch und zur richtigen Zeit?

Warmwasser braucht höhere Temperaturen als die Heizung und macht im Jahr rund ein Fünftel der Wärme aus. Eine
Ladung ist die Zeit, in der das Umschaltventil auf Warmwasser steht.

| Prüfung | Was wird geprüft? |
|---|---|
| W1 Gütegrad Warmwasser | Wie effizient die Wärmepumpe beim Warmwasser arbeitet, mit denselben Grenzen wie beim Heizen; dazu die Arbeitszahl. Braucht einen Stromzähler mit Nachkommastellen. |
| W2 Speichertemperatur | Auf welche Temperatur das Warmwasser eingestellt ist (aktuelles Soll; ohne Soll-Sensor die Speichertemperatur nach dem Laden der letzten 7 Tage). Eine Umstellung wirkt sofort. Grün von 50 bis 60 °C. Darunter grün, solange der Speicher regelmäßig auf 60 °C aufgeheizt wird (Abstand einstellbar, Vorgabe 7 Tage), sonst gelb. Gelb auch über 60 °C, weil das nur Strom kostet. |
| W3 Aufheizen auf 60 °C | Wie oft die Legionellenschaltung läuft und wie viel der Heizstab dabei braucht. Gelb bei mehr als zweimal pro Woche. Ob eine fehlende Aufheizung ein Problem ist, bewertet W2. |
| W4 Speicherverlust | Wie viel Wärme der Speicher nachts verliert, umgerechnet auf die Klassen des Energielabels. Grün bis Klasse D (die Schätzung ist etwa eine Klasse unsicher). Braucht den Speicherinhalt. |
| W5 Ladezeitpunkt | Ob zu einer kalten Tageszeit geladen wird; gelb, wenn Laden zur wärmsten Tageszeit mindestens 10 % des Warmwasserstroms sparen würde. Mit den Duschzeiten des Haushalts sagt der Text, ob ein Ladefenster passt. |
| W6 Zapfmenge und Austausch | Wie viel Warmwasser der Haushalt am Tag braucht (als Duschwasser 40 °C), wie oft der Speicherinhalt ausgetauscht wird und wie viele Liter ein voller Speicher bei 45, 50 und 55 °C hergibt. Grün bei Austausch mindestens alle 3 Tage, gelb bis 7 Tage, rot darüber (DVGW). Mit den Personen des Haushalts kommt der übliche Bedarf zum Vergleich dazu. |

### Audit 5 – Kosten: Was kostet die Wärme, lohnt der Tarif?

Rechnet den gemessenen Strom mit Ihren Preisen in Euro um. Die Preise tragen Sie in den Anlagendaten ein; steht der
Stromzähler der Wärmepumpe im Energie-Dashboard, wird dessen Preis vorgeschlagen.

| Prüfung | Was wird geprüft? |
|---|---|
| K1 Wärmepreis | Was eine Kilowattstunde Wärme in der letzten Woche gekostet hat, im Vergleich zum früheren Brennstoff (z. B. Gas). Grün bis 10 % teurer (Messgenauigkeit). |
| K2 Kosten pro Jahr | Strom und Kosten aufs Jahr hochgerechnet, mit der Ersparnis gegenüber dem früheren Brennstoff (nur Info). Mit der Wohnfläche dazu der Verbrauch je m² und die ungefähre Klasse im Energieausweis, mit den Personen die Kosten je Person. Braucht die Gradtage des Wohnorts und 14 Tage. |
| K3 Wärmepumpentarif | Ob sich ein eigener Wärmepumpentarif mit zweitem Zähler gegenüber Haushaltsstrom lohnt, und ab welchem Haushaltsstrompreis, Preisabstand zum Haushaltsstrom bzw. Jahresverbrauch er sich lohnen würde (mit Diagramm). Hinweis auf das reduzierte Netzentgelt nach § 14a EnWG, das an den eigenen Zähler gebunden ist. |
| K4 Strompreis dynamisch | Ob die Wärmepumpe bevorzugt in teuren Stunden läuft. Gibt es nur, wenn ein dynamischer Strompreis zugeordnet ist. |
| K5 Sperrzeiten | Nur mit Sperrsignal des Netzbetreibers: wie oft und wie lange gesperrt oder gedimmt wird; gelb, wenn währenddessen oder danach der Heizstab nachheizt. |

#### Vergleich mit anderen Heizsystemen

Im Zeitstrahl zeigt das Audit Kosten zum eigenen Wärmepreis gestrichelte Linien für andere Heizsysteme: Heizöl,
Erdgas, Holzpellets, Fernwärme, Stromdirektheizung. Gerechnet wird Brennstoffpreis ÷ Nutzungsgrad, in ct je kWh
Wärme (Werte und Quellen: [Spezifikation 7.3](docs/specification.md#73-wärmepreise-anderer-heizsysteme-zeitstrahl)).
Für die frühere Heizung gilt der eigene Nutzungsgrad aus den Anlagendaten. Die Linie für die Stromdirektheizung
entsteht aus dem Arbeitspreis des Haushaltsstroms, dafür braucht es keinen Sensor.

Die übrigen Preise holt das Audit nicht selbst. Es nimmt jeden Sensor, der das Attribut `heating_system` trägt, z. B.
aus der Integration [heating-energy-prices](https://github.com/NuckNuck/heating-energy-prices) (amtliche und
Verbandspreise, eigene Vergleichspreise) oder einem eigenen Sensor für den Heizölpreis des örtlichen Händlers. Mit
der Home-Assistant-Integration [Scrape](https://www.home-assistant.io/integrations/scrape/) geht das ohne
Programmieren:

```yaml
# configuration.yaml – Scrape-Sensor anlegen (Einstellungen → Geräte & Dienste → Scrape), dann:
homeassistant:
  customize:
    sensor.heizoel_haendler:
      heating_system: heating_oil       # heating_oil, natural_gas, wood_pellets, district_heating, direct_electric
      source: Händler vor Ort
      source_kind: local                # official, association, commercial, local
```

Der Sensor braucht eine Einheit, z. B. `€/100 L` für Heizöl, `ct/kWh` für Gas, `€/t` für Pellets. Enthält der Preis
schon Grundpreis und Messung, setzt man zusätzlich `includes_fixed_charges: true`; hat ein Angebot einen eigenen
Grundpreis, kommt er als `annual_base_fee` (€ im Jahr) dazu. Abschalten lässt sich der Vergleich in den Anlagendaten,
Abschnitt Kosten.

#### Feste Kosten im Wärmepreis

Der eigene Wärmepreis enthält, was die Wärmepumpe zusätzlich kostet: mit eigenem Zähler den Grundpreis des
Wärmepumpentarifs und das Messstellenentgelt, am Haushaltszähler nichts (der Grundpreis des Haushaltsstroms fällt
auch ohne Wärmepumpe an). Die festen Kosten werden über die Wärme eines Jahres verteilt, damit Sommertage mit wenig
Wärme nicht ausschlagen. Die Jahreswärme kommt aus der Hochrechnung (K2), vorher aus dem früheren Jahresverbrauch laut
Abrechnung. Fehlt beides, steht im Audit „Grundpreis noch nicht eingerechnet“. Fehlt eine Angabe, erscheint unter
**Einstellungen → Reparaturen** „Feste Kosten der Wärmepumpe fehlen“ mit einem kleinen Formular, und jedes Audit in
der Karte hat einen Link **⚙ Einstellungen**.

#### Vertrags-Sensoren: Preise mit Stichtag

Ändert sich ein Strompreis, rechnet das Audit mit den Preisen aus den Anlagendaten alle Tage des Auswertefensters mit
dem neuen Preis. Mit einem **Vertrags-Sensor** gilt jeder Preis ab seinem Stichtag: Jeder Tag wird mit dem Preis
gerechnet, der an diesem Tag galt, auch die Tage aus der Langzeitstatistik. Die Rollen heißen **Vertrag
Wärmepumpenstrom** und **Vertrag Haushaltsstrom** (Schritt „Tarif“). Welche Integration den Sensor liefert, ist egal;
das Audit liest nur den Vertrag (Spezifikation 7.4): Zustand = aktueller Arbeitspreis brutto in `€/kWh` oder `ct/kWh`,
Attribut `energy_type` = `electricity`, Attribut `price_schedule` mit `valid_from`, `energy_price_eur_kwh` und
`fixed_eur_year` je Stichtag, Attribut `fixed_eur_year` mit den aktuellen festen Kosten.

- **Vertrag Wärmepumpenstrom:** ersetzt Arbeitspreis, Zählerart und feste Kosten der Wärmepumpe aus den Anlagendaten;
  die Wärmepumpe gilt als eigener Zähler. Ein dynamischer Strompreis hat für den Arbeitspreis weiter Vorrang, die
  festen Kosten kommen dann trotzdem aus dem Vertrag.
- **Vertrag Haushaltsstrom:** sein aktueller Arbeitspreis ersetzt den Haushaltsstrompreis (K3, Vergleichslinie
  Stromdirektheizung).
- Die Felder in den Anlagendaten bleiben gespeichert und sichtbar, werden aber nicht gelesen, solange die Rolle gesetzt ist.
- Ist ein zugeordneter Sensor nicht verfügbar oder erfüllt er den Vertrag nicht, gibt es **keinen Rückfall** auf die
  Anlagendaten: Die Kostenprüfungen sind „nicht bewertbar“ und nennen den Grund, das Log warnt einmal je Sensor.
- Tage vor dem ersten Preis im Vertrag haben keine Kosten: K1 ist „nicht bewertbar“, solange sie zu den letzten 7 Tagen
  gehören. K2 rechnet nur über Tage mit Preis und nennt die Zahl der ausgelassenen Tage („12 Tage vor Vertragsbeginn
  nicht eingerechnet“); reichen die übrigen Tage nicht für die Hochrechnung (14 Tage), bleibt K2 „nicht bewertbar“.


### Was bringt eine Aktion?

Bei jeder gelben oder roten Prüfung steht, was die vorgeschlagene Aktion ungefähr im Jahr bringt oder kostet, in
kWh Strom und Euro, und mit welcher anderen Prüfung sie im Zielkonflikt steht (z. B. „mehr Hygiene kostet Strom“).
Oben in der Karte stehen die bis zu fünf Aktionen mit der größten Ersparnis. Grundlage ist die Hochrechnung aufs Jahr
(ab 14 Tagen, braucht die Gradtage) und Ihr Strompreis; es sind grobe Schätzungen zum Sortieren.

### Wann gibt es ein Ergebnis?

Viele Prüfungen brauchen Zeit: eine Woche für die Effizienz, 14 Tage für die Starts pro Jahr, 20 Messfenster für
einen belastbaren Fühlervergleich. Oben in der Karte zeigt ein Balken, **wie viele Daten schon da sind und an welchem Tag
jedes Audit voraussichtlich fertig ist** (ein farbiger Strich je Audit). Was jedem Audit noch fehlt, erscheint, wenn
man mit der Maus über den Balken fährt oder auf das **?** daneben tippt.

### Ereignisse: „Ich habe etwas verstellt“

Wenn an der Anlage etwas geändert wird – Heizkurve, Pumpenstufe, Heizkörperventile, hydraulischer Abgleich –, trägt
man das als **Ereignis** ein. Das Ereignis ist eine Markierung: Die Audits rechnen danach genauso weiter wie vorher,
nichts wird zurückgesetzt (seit 0.21.0). Im **Zeitstrahl** steht es als senkrechte Linie; dort sieht man, ob sich die
Tageswerte seitdem verbessern oder verschlechtern. Springt eine Prüfung in den Tagen danach um, lohnt der Blick, ob
es mit dem Ereignis zusammenhängt. Über der Tabelle steht das letzte Ereignis.

### Zeitstrahl

Eine zweite Karte zeigt je Tag einen Wert pro Audit (Gütegrad, Pufferverlust, Starts pro Tag, Gütegrad Warmwasser,
Wärmepreis, Datenabdeckung) mit
denselben Ampelgrenzen, dazu die Ereignisse als senkrechte Linien. Die Tageswerte speichert die Integration selbst,
sie bleiben also auch erhalten, wenn Home Assistant die alten Rohdaten löscht. Der Zeitstrahl beginnt mit dem
ersten Tag, an dem Messwerte ankamen; Lücken danach bleiben sichtbar. Oben wählt man den gezeigten Zeitraum: 3 Tage, 7 Tage, 30 Tage,
90 Tage (Vorgabe, änderbar mit der Kartenoption `range`), 1 Jahr oder alles; der Browser merkt sich die Auswahl. Im
Kosten-Zeitstrahl zeigt eine durchgezogene Linie den Wärmepreis der früheren Heizung, die gestrichelten Linien die
aktuellen Marktpreise anderer Heizsysteme; welche Linie wofür steht, zeigt die Legende.

## Was brauche ich?

1. **Home Assistant** ab Version **2026.10**.
2. **Eine Luft-Wasser-Wärmepumpe, deren Messwerte in Home Assistant ankommen.** Wie das geht, hängt vom Hersteller
   ab. Entwickelt und getestet wurde mit einer **Mitsubishi Ecodan** und der Schnittstelle
   [Mahtanar](https://github.com/tinwer-group/mahtanar) mit der ESPHome-Firmware
   [esphome-ecodan-hp](https://github.com/gekkekoe/esphome-ecodan-hp). Jede andere
   Wärmepumpe geht auch, sofern die Werte unten als Entitäten in Home Assistant vorhanden sind. Wie diese Anlage
   aufgebaut und eingerichtet ist, steht im Beispiel
   [Mitsubishi Ecodan mit Mahtanar](docs/examples/mitsubishi_ecodan_mahtanar.md).
3. **Ein eigener Stromzähler für die Wärmepumpe**, dessen Zählerstand (kWh) in Home Assistant ankommt – z. B. über
   einen Infrarot-Lesekopf am Zähler. Schätzungen der Wärmepumpe selbst reichen nicht für ein Urteil.
4. Empfohlen: **InfluxDB** als Langzeitspeicher (Home-Assistant-Integration „InfluxDB“, Version 2). Ohne InfluxDB nutzt
   das Audit die normale Aufzeichnung von Home Assistant, die standardmäßig nur 10 Tage zurückreicht. Für die Tage
   davor nimmt es Arbeitszahl und Kosten aus der Langzeitstatistik von Home Assistant, sobald es eine Woche eigene
   Messwerte hat (Wärme dann vom Wärmezähler der Steuerung, mit den eigenen Messwerten korrigiert).
5. Optional: **ein Raumthermometer** im wichtigsten Raum (für T6) und die **Speichertemperatur** des Warmwassers
   (für das Audit Warmwasser).

### Welche Messwerte werden genutzt?

Bei der Einrichtung ordnen Sie jedem Messwert eine vorhandene Entität zu. **Jedes Feld ist freiwillig.** Fehlt ein
Wert, zeigen nur die Prüfungen, die ihn brauchen, „nicht bewertbar“ – alles andere läuft trotzdem.

| Messwert | Wofür | Wichtig? |
|---|---|---|
| Verdichter läuft (an/aus) | Starts, Laufzeiten, fast alle Prüfungen | **sehr wichtig** |
| Stromzähler Wärmepumpe (kWh) | Effizienz, Heizstab-Anteil | **sehr wichtig** |
| Vorlauf- und Rücklauftemperatur | Wärme, Fühlervergleich | **sehr wichtig** |
| Durchfluss (l/min) | Wärme | **sehr wichtig** |
| Außentemperatur der Wärmepumpe | Gütegrad, Außenfühler | **sehr wichtig** |
| Lebenszeichen der Schnittstelle (z. B. Betriebszeit) | erkennt Lücken und Neustarts | wichtig |
| Abtauung aktiv, Warmwasserbetrieb (3-Wege-Ventil) | trennt Heizen, Warmwasser und Abtauen | wichtig |
| Primärpumpe läuft | Fühlervergleich D4 | wichtig |
| Verdichterfrequenz | Modulation C7 | nützlich |
| Heizstab, Zusatzheizung 1 und 2 | Heizstab-Anteil C5 | nützlich |
| Wetterdienst (z. B. `weather.home`) | Vergleich Außenfühler D10 | nützlich |
| Stromverbrauch und Datum laut Steuerung | Plausibilität D5, D6 | nützlich |
| Soll-Vorlauf, Vor-/Rücklauf hinter Puffer, Heizkreispumpe | Audit Vorlauf (nur mit Puffer oder Weiche) | je nach Anlage |
| Raumtemperatur | Reserve der Heizkurve T6 | nützlich |
| Warmwasser-Speichertemperatur, Sollwert | Audit Warmwasser | für dieses Audit nötig |
| Dynamischer Strompreis, Sperrsignal des Netzbetreibers | Audit Kosten K4, K5 | nur falls vorhanden |
| Vertrags-Sensoren für Wärmepumpen- und Haushaltsstrom (Preise mit Stichtag) | Audit Kosten K1–K3 | nur falls vorhanden, ersetzen die Preise der Anlagendaten |
| Einstellbare Werte der Schnittstelle (Pumpenstufe, Heizkurve, Taktsperre) | konkrete Vorschläge in der Spalte „Aktion“ | optional |

## Installation – Schritt für Schritt

Es gibt zwei Wege. **Weg A (HACS)** ist der einfachere, wenn HACS schon installiert ist. Sonst **Weg B** (Dateien von
Hand kopieren).

### Weg A: über HACS

HACS ist ein „App-Store“ für Erweiterungen von Home Assistant. Falls noch nicht vorhanden:
[Anleitung zur HACS-Installation](https://hacs.xyz/docs/use/). Ab Home Assistant 2026.11 ersetzt der eingebaute
**Marketplace** HACS; dort das Repository genauso als benutzerdefiniertes Repository (Typ Integration) hinzufügen.

1. In Home Assistant links auf **HACS** klicken.
2. Oben rechts auf die **drei Punkte ⋮** → **Benutzerdefinierte Repositories**.
3. Bei *Repository* eintragen: `https://github.com/NuckNuck/air-water-heatpump-audit`
   Bei *Typ*: **Integration** wählen → **Hinzufügen**.
4. In HACS nach **Luft-Wasser-Wärmepumpen-Audit** suchen, anklicken → unten rechts **Herunterladen** → nochmal **Herunterladen**.
5. **Home Assistant neu starten:** Einstellungen → oben rechts ⋮ → **Home Assistant neu starten** → **Neu starten**.
   Etwa eine Minute warten.

Weiter mit [Einrichten](#einrichten).

**Updates:** Jede neue Version erscheint als [Release](https://github.com/NuckNuck/air-water-heatpump-audit/releases)
mit Änderungsliste ([CHANGELOG.md](CHANGELOG.md)). HACS meldet sie unter **Einstellungen** als Update → **Installieren**
→ Home Assistant neu starten. Über HACS → Luft-Wasser-Wärmepumpen-Audit → ⋮ → **Erneut herunterladen** lässt sich
auch eine ältere Version wählen.

### Weg B: Dateien von Hand kopieren

1. Auf dieser Seite oben auf den grünen Knopf **Code** → **Download ZIP**. Die ZIP-Datei auf dem Computer entpacken.
2. In Home Assistant das Add-on **Samba share** oder **File editor** installieren (Einstellungen → Add-ons →
   Add-on-Store), damit man an die Dateien von Home Assistant kommt.
3. Im Ordner `config` von Home Assistant einen Ordner `custom_components` anlegen, falls es ihn noch nicht gibt.
4. Aus der entpackten ZIP-Datei den Ordner `custom_components/air_water_heatpump_audit` **komplett** dorthin kopieren.
   Danach muss es `config/custom_components/air_water_heatpump_audit/manifest.json` geben.
5. **Home Assistant neu starten** (Einstellungen → ⋮ → Home Assistant neu starten).

### Einrichten

1. **Einstellungen** → **Geräte & Dienste** → unten rechts **Integration hinzufügen**.
2. Nach **Luft-Wasser-Wärmepumpen-Audit** suchen und anklicken.
3. **Profile und Audits:**
   - *Schnittstelle zur Wärmepumpe:* Gibt es Ihre Schnittstelle in der Liste (z. B. Mitsubishi Ecodan mit ESPHome),
     wählen Sie sie aus – dann sind die folgenden Felder schon ausgefüllt (beim Ecodan-Profil für deutsche und
     englische Labels der Firmware). Sonst **Keins**.
   - *Modell der Wärmepumpe:* liefert Werte aus dem Datenblatt. Steht Ihr Modell nicht drin: **Keins**.
   - *Audits:* Haken bei den Audits, die laufen sollen. **Datenbasis** ist empfohlen – sie zeigt, wie belastbar die
     anderen Urteile sind. Weitere Audits lassen sich später jederzeit zuschalten.
4. Nun kommen sieben Seiten, auf denen Sie die Messwerte zuordnen (siehe Tabelle oben). In jedem Feld kann man tippen,
   um die passende Entität zu suchen, z. B. „vorlauf“ oder „flow“. Was es bei Ihrer Anlage nicht gibt, **leer
   lassen**.
   - **Betriebssignale:** Verdichter, Pumpe, Abtauen, Warmwasser, Heizstab, Lebenszeichen.
   - **Messwerte:** Stromzähler, Vor- und Rücklauf, Durchfluss, Außentemperatur, Wetterdienst.
   - **Werte der Steuerung:** Stromverbrauch und Datum, wie die Wärmepumpe sie selbst meldet, dazu ihr Wärmezähler für heute. Er zählt weiter, auch wenn Home Assistant kurz aus ist, und füllt solche Lücken in den Tageswerten auf.
   - **Heizkreis und Raum:** nur ausfüllen, wenn zwischen Wärmepumpe und Heizkörpern ein Pufferspeicher oder eine
     hydraulische Weiche sitzt, und für den Raumthermometer.
   - **Warmwasser:** Speichertemperatur und Sollwert.
   - **Tarif:** nur bei dynamischem Strompreis, wenn der Netzbetreiber die Wärmepumpe sperren darf und das
     Signal in Home Assistant ankommt, oder wenn Vertrags-Sensoren mit Preisen und Stichtagen vorhanden sind (siehe
     [Vertrags-Sensoren](#vertrags-sensoren-preise-mit-stichtag)).
   - **Stellgrößen:** nur, wenn Ihre Schnittstelle diese Werte verstellen kann. Das Audit ändert **nie** selbst etwas.
5. **Absenden.** Die Integration rechnet einmal pro Stunde und direkt nach jedem Neustart.

Später ändern:

- **Audit zuschalten:** Einstellungen → Geräte & Dienste → Luft-Wasser-Wärmepumpen-Audit → **Audit hinzufügen**.
- **Audit abschalten:** auf derselben Seite beim Eintrag des Audits (z. B. „Audit: Leistung“) ⋮ → **Löschen**. Seine
  Anzeigen verschwinden mit.
- **Messwerte anders zuordnen:** beim Haupteintrag ⋮ → **Neu konfigurieren**.

**Umstieg von „WP-Audit“:** Wer die Vorgängerin (interner Name `heatpump_audit`) noch eingerichtet hat, bekommt beim
Einrichten die Wahl **Aus WP-Audit übernehmen**. Übernommen werden die Zuordnung der Messwerte, die Anlagendaten, die
Ereignisse und die gespeicherten Tageswerte des Zeitstrahls; alle Audits werden zugeschaltet. Danach den alten Eintrag
„WP-Audit“ löschen.

### Anlagendaten ergänzen (empfohlen)

Manches lässt sich nicht messen, sondern steht im Datenblatt. Ohne diese Angaben zeigen einzelne Prüfungen „nicht
bewertbar – Stammdaten fehlen“.

**Einstellungen → Geräte & Dienste → Luft-Wasser-Wärmepumpen-Audit → Zahnrad ⚙ (Konfigurieren) → Anlagendaten:**

- **Anlage:** Art der Verbindung zwischen Wärmepumpe und Heizkreis (direkt, Pufferspeicher, Weiche), Mindestdurchfluss
  der Wärmepumpe, größter Förderstrom der Heizkreispumpe, kleinste Heizleistung laut Datenblatt, Leistung von
  Heizstab und Zusatzheizung (alles aus Datenblatt, Typenschild oder Installationshandbuch – im Zweifel den
  Installateur fragen).
- **Warmwasser:** Inhalt des Speichers (Typenschild), Kaltwassertemperatur (ohne genaueren Wert 10 °C) und wie oft
  die Legionellenschaltung den Speicher auf 60 °C aufheizt.
- **Standort und Komfort:** Heizstunden pro Jahr am Wohnort (aus der Klimakarte des Bundesverbands Wärmepumpe),
  Gradtage pro Jahr (z. B. aus dem Gradtagzahlen-Rechner des IWU), die gewünschte Raumtemperatur und die Wohnfläche.
- **Kosten:** (Mit zugeordnetem Vertrags-Sensor gelten dessen Werte statt der Felder zu Arbeitspreis, Zähler, Grundpreis,
  Zählermiete und Haushaltsstrom.) Arbeitspreis des Wärmepumpenstroms (Arbeitspreise wahlweise in ct/kWh oder €/kWh, wie im Vertrag); ob die Wärmepumpe einen eigenen Zähler hat, und dann Grundpreis
  des Wärmepumpen-Stromtarifs (Stromanbieter) und Zählermiete bzw. Messstellenentgelt (Messstellenbetreiber), je
  mit Auswahl „pro Monat“ oder „pro Jahr“, so wie es im Vertrag oder auf der Rechnung steht (leer = nicht eingetragen,
  0 = gibt es nicht); bei eigenem Zähler der Haken, ob der Tarif das reduzierte Netzentgelt nach § 14a EnWG
  (Modul 2) enthält (Standard: aus; K3 weist dann darauf hin, dass es beim Zusammenlegen entfiele); Preis des
  Haushaltsstroms; frühere Heizung mit Jahresverbrauch laut Abrechnung (z. B. 20.000 kWh Gas oder 2.000 Liter Heizöl),
  Preis und Nutzungsgrad zum Vergleich. Für Gas den Preis je abgerechneter kWh inklusive Grundpreis-Anteil
  eintragen; der vorgeschlagene Nutzungsgrad 0,86 ist das Mittel von Gas-Brennwertkesseln im Feld. Dazu der
  Schalter, ob der Zeitstrahl die Wärmepreise anderer Heizsysteme zeigt (Standard: an).
- **Auswertung:** wie viele Tage zurück gerechnet wird, ab wann Daten gelten (z. B. ab Einbau der Schnittstelle) und
  ob InfluxDB oder die normale Aufzeichnung genutzt wird („auto“ wählt selbst).

### Personen im Haushalt

Für das Audit Warmwasser: **Einstellungen → Geräte & Dienste → Luft-Wasser-Wärmepumpen-Audit → Zahnrad ⚙
(Konfigurieren) → Haushalt**, dann „Neue Person anlegen“ oder eine Person zum Ändern oder Löschen wählen. Je Person Name, Geburtsjahr, wann sie hier wohnt und wann sie meistens duscht. Für Kinder, die
abwechselnd bei beiden Eltern leben, gibt es Wechselwochen (z. B. eine Woche hier, eine Woche dort, ab einem
Startdatum) oder bestimmte Tage (z. B. jedes zweite Wochenende). Duschen und Bäder pro Woche können leer bleiben;
dann rechnet das Audit mit typischen Werten für das Alter.

### Karte auf dem Dashboard anzeigen

Die Karten liefert die Integration mit und meldet sie selbst bei Home Assistant an – es ist nichts zu installieren.

1. Nach der Einrichtung einmal den Browser neu laden (Taste **F5**; in der Handy-App: Einstellungen der App →
   Companion App → Debugging → Frontend-Cache zurücksetzen).
2. Gewünschtes Dashboard öffnen → oben rechts ✏ **Bearbeiten** → **Karte hinzufügen** → ganz unten **Manuell** und
   Folgendes einfügen:

```yaml
type: vertical-stack
cards:
  - type: custom:air-water-heatpump-audit-card
  - type: custom:air-water-heatpump-audit-timeline-card
```

3. **Speichern.** Die erste Karte zeigt alle zugeschalteten Audits, die zweite den Zeitstrahl. Tipp: Die Tabelle ist
   breit. Am besten wirkt sie in einer eigenen Ansicht mit dem Ansichtstyp **Panel (eine Karte)**.

Nur bestimmte Audits zeigen: bei der ersten Karte eine Liste angeben, z. B.

```yaml
type: custom:air-water-heatpump-audit-card
entities:
  - sensor.air_water_heatpump_audit_efficiency
  - sensor.air_water_heatpump_audit_capacity
```

### Ereignis eintragen

Nach jeder Änderung an der Anlage:

in der **Zeitstrahl-Karte** auf **Ereignis hinzufügen** (nur für Administratoren sichtbar). Zeitpunkt, Art (z. B.
„Heizkurve geändert“) und eine kurze Notiz eintragen. Die Ereignisliste unter dem Zeitstrahl zeigt die neuesten
Ereignisse zuerst und ab 10 Einträgen eine Bildlaufleiste; ✎ ändert ein Ereignis, ✕ löscht es. Übernimmt man einen Vorschlag der Karte, trägt sie das Ereignis selbst ein.

Danach rechnet die Integration alle Audits neu; das dauert je nach Datenmenge eine halbe Minute oder länger. Die
bisherigen Ergebnisse bleiben so lange stehen, oben in den Karten zeigt „Wird aktualisiert …“ mit einem Balken den
Fortschritt.

## Häufige Fragen

**Ändert die Integration etwas an meiner Wärmepumpe?**
Nein. Sie liest nur Messwerte und erzeugt eigene Anzeige-Sensoren. Vorschläge in der Spalte „Aktion“ setzt man selbst
um – oder lässt sie vom Fachbetrieb umsetzen.

**Fast alles ist grau.**
Normal in den ersten Tagen. Der Balken oben in der Karte zeigt, wann welches Audit fertig ist. Bleibt eine Prüfung
dauerhaft grau, steht in der Erläuterung, welcher Messwert oder welche Anlagenangabe fehlt.

**Die Karte zeigt „Custom element doesn't exist“.**
Der Browser hat noch die alte Seite im Speicher: Seite neu laden (F5). Hilft das nicht und Lovelace läuft im
YAML-Modus, die Ressource von Hand eintragen: URL `/air_water_heatpump_audit/air-water-heatpump-audit-card.js`, Typ
JavaScript-Modul.

**Gelb heißt kaputt?**
Nein. Gelb heißt: Hier lässt sich vermutlich etwas verbessern. Die Erklärung hinter dem „?“ sagt, warum.

**Funktioniert das auch mit einer Sole- oder Wasser-Wärmepumpe?**
Noch nicht. Der Gütegrad (E3) rechnet mit der Außenluft als Wärmequelle, Abtauen (C6) gibt es nur bei
Luft-Wasser-Wärmepumpen.

**Wie entferne ich die Integration?**
Einstellungen → Geräte & Dienste → Luft-Wasser-Wärmepumpen-Audit → ⋮ → **Löschen**, danach in HACS entfernen (bzw.
den Ordner `custom_components/air_water_heatpump_audit` löschen) und die Ressource unter Dashboards → Ressourcen
entfernen.

## Für Entwickler

- `custom_components/air_water_heatpump_audit/` – Integration: Datenquelle (Recorder oder InfluxDB 2 über die
  vorhandene InfluxDB-Integration) → zugeschaltete Audits → Ergebnis-Sensoren und Lovelace-Karten.
  - `audit_core/` – alle Prüfungen als reines Python ohne Abhängigkeiten und ohne Herstellerbezug; kennt die Anlage
    nur über Rollen und Stammdaten. `audit_core` im Projektroot ist ein Symlink darauf.
    - `audits/` – ein Modul je Audit (`AUDIT = AuditSpec(...)`: Rollen, Stammdaten, Prüfungen, Zeitstrahl),
      `registry.py` die Schnittstelle, `context.py` die gemeinsamen Grundgrößen (Fühler-Offset, Wärme, Zyklen,
      Datenqualität), `runner.py` rechnet die zugeschalteten Audits. Neues Audit: Modul anlegen, in
      `audits/__init__.py` eintragen, Texte in `translations/*.json`, `help.py` und `actions.py` ergänzen.
  - `profiles.py` – Vorschläge für bekannte Schnittstellen und Modelle (außerhalb des Kerns). Je Schnittstelle eine
    Grundform und weitere Schreibweisen (`INTERFACE_VARIANTS`, z. B. je Sprache der Firmware-Labels); der Config
    Flow schlägt die erste vor, die es in der Instanz gibt.
  - `frontend/air-water-heatpump-audit-card.js` – `custom:air-water-heatpump-audit-card` (Ampel, Datenreife,
    Tabelle) und `custom:air-water-heatpump-audit-timeline-card` (Zeitstrahl); die Integration trägt die Datei selbst
    als Lovelace-Ressource ein.
  - `brand/` – Icon für Home Assistant ab 2026.3 (`icon.png` 256 px, `icon@2x.png` 512 px), erzeugt aus
    `docs/brand/icon.svg`.
- Einträge: Haupteintrag = Anlage (Rollen, Stammdaten), Untereinträge `audit` (je zugeschaltetem Audit, mit eigenem
  Gerät). Ereignisse und Personen stehen als Listen `events` und `household` in den Optionen (`records.py`); die
  Karte schreibt Ereignisse über die WebSocket-Befehle `air_water_heatpump_audit/event/save` und `…/event/delete`
  (nur Admins). Bis 0.18.0b6 waren beide Untereinträge; die Migration auf Version 1.2 zieht sie um.
- Sensoren: `sensor.air_water_heatpump_audit_<audit>` (Gesamturteil, Attribute `dq`, `checks`, `readiness`,
  `audit_name`, `color`), `sensor.air_water_heatpump_audit_<id>_<key>` je Prüfung (Zustand = Urteil, Attribute
  `value`, `unit`, `text`, `origin`, `details`, `progress`, `help`, `action`),
  `sensor.air_water_heatpump_audit_timeline` (Tageswerte, Skalen, zugeschaltete Audits, Ereignisse),
  `sensor.air_water_heatpump_audit_cop_365_days` (Arbeitszahl der letzten 365 Tage, Attribute `days`, `first_day`,
  `last_day`, `heat_kwh`, `electricity_kwh`, `complete`; Spezifikation 4.3).
- K2-Attribute für Dashboards: `details` des Prüfungs-Sensors K2 (`annual_cost`) enthält neben dem
  Jahresergebnis die Kennwerte der Stromgeraden `electricity_base_wh_day` (Grundlast, Wh/Tag),
  `electricity_wh_per_degree_day` (Wh je Gradtag, beide ganze Zahlen) und `annual_degree_days`. Monatsprognose =
  Grundlast × Tage + Steigung × Monatsgradtage; (365 × Grundlast + Steigung × `annual_degree_days`) / 1000 ergibt
  `electricity_kwh` (bis auf Rundung). Bei grober Hochrechnung ist die Grundlast 0, bei nicht bewertbarem K2 fehlen
  die Keys.
- Fortschritt eines Laufs: WebSocket-Abo `air_water_heatpump_audit/progress/subscribe` (Spezifikation 8.1).
- `prototype/` – Kommandozeilen-Bericht direkt aus InfluxDB:
  `python3 -m prototype.run_audit [START] [ENDE] [--site prototype/site.json]`; Vorlage
  `prototype/site.example.json`, Verbindung über `HEATPUMP_AUDIT_INFLUX_URL` und `HEATPUMP_AUDIT_CREDENTIALS`.
- Tests: `python3 -m unittest` (Kern, inkl. Vergleichsbericht `tests/golden/` einer synthetischen Anlage),
  `pytest tests_ha` in einer venv mit `pytest-homeassistant-custom-component` (Integration).
- Texte: Zahlen mit `audit_core.result.num()` (Dezimalkomma), Anzahlen mit `count(n, Einzahl, Mehrzahl)`. In
  `strings.json`/`translations/*.json` sind `{…}` Platzhalter – jede Sprache braucht genau die des englischen Texts
  (Test `test_translation_placeholders_match_english`), Beispiele mit Klammern also nicht in diese Dateien.
- Release: Version in `manifest.json` erhöhen und den Abschnitt `## [Unveröffentlicht]` in `CHANGELOG.md` zur neuen
  Version machen (Test `test_manifest_version_has_changelog_section` prüft, dass beides passt), auf `main` mergen,
  dann `git tag vX.Y.Z && git push origin vX.Y.Z`. Der Workflow `.github/workflows/release.yml` prüft Tag und
  Manifest und legt das GitHub-Release mit dem Changelog-Abschnitt als Text an; HACS bietet es danach als Update an.
- Fachliche Grundlage (Rollen, Stammdaten, jede Prüfung mit Gate, Schwellen und Quellen):
  [`docs/specification.md`](docs/specification.md).
- Aufbau und Entscheidungen: [`docs/audit_modules_design.md`](docs/audit_modules_design.md).

## Lizenz

[MIT](LICENSE). Kurz: Sie dürfen die Integration frei nutzen, ändern und weitergeben, auch kommerziell. Einzige Pflicht: Der Lizenztext und der Copyright-Vermerk bleiben erhalten. Es gibt keine Gewährleistung und keine Haftung.
