"""Vertrags-Sensoren: Strompreise und feste Kosten mit Gültigkeit ab Stichtag (Spezifikation 7.4).

Ein Vertrags-Sensor liefert den Arbeitspreis und die festen Kosten eines Stromvertrags als Preisliste mit
Stichtagen. Jeder Tag wird mit dem Preis gerechnet, der an diesem Tag galt; eine spätere Preisänderung ändert die
Kosten früherer Tage nicht. Das Audit kennt keine Integration, die den Sensor liefert, sondern nur den Vertrag
(Attribute, Einheit). Reine Daten: Home Assistant liest Zustand und Attribute und reicht sie als `raw` weiter.

Ist eine Vertrags-Rolle zugeordnet, aber der Sensor unbrauchbar, gibt es keinen Rückfall auf die Stammdaten:
`Contract.error` nennt den Grund, die Kostenprüfungen sind dann „nicht bewertbar“.
"""

from __future__ import annotations

import math
from bisect import bisect_right
from dataclasses import dataclass
from datetime import date

ROLE_HEAT_PUMP = "heat_pump_contract"
ROLE_HOUSEHOLD = "household_contract"
CONTRACT_ROLES = (ROLE_HEAT_PUMP, ROLE_HOUSEHOLD)

ENERGY_TYPE_ELECTRICITY = "electricity"
ATTR_ENERGY_TYPE = "energy_type"
ATTR_SCHEDULE = "price_schedule"
ATTR_FIXED = "fixed_eur_year"
ENTRY_VALID_FROM = "valid_from"
ENTRY_PRICE = "energy_price_eur_kwh"
ENTRY_FIXED = "fixed_eur_year"

# Einheit des Zustands (klein, ohne Leerzeichen, EUR = €) → Faktor auf €/kWh
_UNIT_FACTORS = {"€/kwh": 1.0, "ct/kwh": 0.01}
_NO_VALUE_STATES = ("unknown", "none", "")


@dataclass(frozen=True)
class Contract:
    """Geprüfter Vertrags-Sensor. Bei `error` sind die übrigen Werte leer."""

    entity_id: str
    price_now: float | None = None  # aktueller Arbeitspreis brutto in €/kWh; None = heute kein Preis
    fixed_eur_year: float | None = None  # aktuelle feste Kosten in €/Jahr
    schedule: tuple[tuple[str, float | None, float | None], ...] = ()  # (Stichtag ISO, €/kWh, €/Jahr), aufsteigend
    error: str | None = None  # Grund, warum der Sensor unbrauchbar ist (Text für Prüfungen und Log)

    @property
    def first_day(self) -> str | None:
        return self.schedule[0][0] if self.schedule else None

    def price_on(self, day: str) -> float | None:
        """Arbeitspreis in €/kWh, der am Tag `day` (ISO-Datum) gilt; None vor dem ersten Stichtag oder ohne Preis."""
        i = bisect_right([d for d, _, _ in self.schedule], day)
        return self.schedule[i - 1][1] if i else None


def _number(value) -> float | None:
    """Endliche Zahl ≥ 0 (Zahl oder Zahlentext), sonst None; bool zählt nicht."""
    if isinstance(value, bool) or value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and number >= 0 else None


def _fail(entity_id: str, why: str) -> Contract:
    return Contract(entity_id, error=f"Vertrags-Sensor {entity_id}: {why}")


def _parse_schedule(entity_id: str, raw) -> tuple[tuple, str | None]:
    if not isinstance(raw, (list, tuple)):
        return (), f"Attribut {ATTR_SCHEDULE} fehlt oder ist keine Liste."
    entries = []
    for i, item in enumerate(raw, 1):
        if not isinstance(item, dict):
            return (), f"{ATTR_SCHEDULE}, Eintrag {i}: kein Objekt."
        try:
            day = date.fromisoformat(str(item.get(ENTRY_VALID_FROM))).isoformat()
        except ValueError:
            return (), f"{ATTR_SCHEDULE}, Eintrag {i}: {ENTRY_VALID_FROM} ist kein ISO-Datum."
        values = []
        for key in (ENTRY_PRICE, ENTRY_FIXED):
            if item.get(key) is None:
                values.append(None)
            elif (number := _number(item[key])) is None:
                return (), f"{ATTR_SCHEDULE}, Eintrag {i}: {key} ist keine Zahl ≥ 0."
            else:
                values.append(number)
        entries.append((day, values[0], values[1]))
    entries.sort(key=lambda e: e[0])
    for a, b in zip(entries, entries[1:]):
        if a[0] == b[0]:
            return (), f"{ATTR_SCHEDULE}: Stichtag {b[0]} kommt doppelt vor."
    return tuple(entries), None


def load(raw: dict | None, entity_id: str) -> Contract:
    """Vertrags-Sensor aus `raw` ({state, attributes}) prüfen; `None` = Entität nicht vorhanden.

    Verletzungen des Vertrags (Spezifikation 7.4) ergeben ein `Contract` mit `error`, nie eine Ausnahme."""
    if raw is None:
        return _fail(entity_id, "nicht gefunden.")
    state = raw.get("state")
    if str(state).strip().lower() == "unavailable":
        return _fail(entity_id, "nicht verfügbar.")
    attrs = raw.get("attributes") or {}
    if attrs.get(ATTR_ENERGY_TYPE) != ENERGY_TYPE_ELECTRICITY:
        return _fail(entity_id, f"Attribut {ATTR_ENERGY_TYPE} muss „{ENERGY_TYPE_ELECTRICITY}“ sein.")
    price_now = None
    if str(state).strip().lower() not in _NO_VALUE_STATES:
        factor = _UNIT_FACTORS.get(str(attrs.get("unit_of_measurement") or "").lower().replace(" ", "")
                                   .replace("eur", "€"))
        price_now = _number(state)
        if factor is None:
            return _fail(entity_id, f"Einheit {attrs.get('unit_of_measurement')!r} wird nicht unterstützt "
                                    "(erwartet €/kWh oder ct/kWh).")
        if price_now is None:
            return _fail(entity_id, f"Zustand {state!r} ist kein Arbeitspreis.")
        price_now *= factor
    schedule, why = _parse_schedule(entity_id, attrs.get(ATTR_SCHEDULE))
    if why:
        return _fail(entity_id, why)
    if attrs.get(ATTR_FIXED) is None or (fixed := _number(attrs[ATTR_FIXED])) is None:
        return _fail(entity_id, f"Attribut {ATTR_FIXED} fehlt oder ist keine Zahl ≥ 0.")
    return Contract(entity_id, price_now, fixed, schedule)


def load_all(raw: dict[str, dict] | None) -> dict[str, Contract]:
    """Zugeordnete Vertrags-Rollen prüfen. `raw`: Rolle → {entity_id, state, attributes}; fehlt die Entität, steht nur
    {entity_id} da. Rollen ohne Eintrag sind nicht zugeordnet und fehlen im Ergebnis."""
    out = {}
    for role, item in (raw or {}).items():
        if role in CONTRACT_ROLES and item:
            out[role] = load(item if "state" in item else None, item["entity_id"])
    return out


def apply_to_master(master: dict, contracts: dict[str, Contract]) -> dict:
    """Stammdaten für die Kostenrechnung: Mit Vertrags-Rolle ersetzen deren Werte die Stammdaten (Spezifikation 7.4).

    - `heat_pump_contract`: `tariff_price` = aktueller Preis, Zähler gilt als eigener Zähler, die festen Kosten stehen
      in `contract_fixed_eur_year`; `tariff_base_fee`, `meter_fee` und `heat_pump_meter` der Stammdaten entfallen.
    - `household_contract`: `household_price` = aktueller Preis.
    Bei einem unbrauchbaren Sensor werden die Werte leer, nie die der Stammdaten; `contract_errors` nennt den Grund."""
    out = dict(master)
    errors = {}
    if (c := contracts.get(ROLE_HEAT_PUMP)) is not None:
        out |= {"tariff_price": c.price_now, "heat_pump_meter": "separate_meter", "tariff_base_fee": None,
                "meter_fee": None, "contract_fixed_eur_year": c.fixed_eur_year}
        if c.error:
            errors[ROLE_HEAT_PUMP] = c.error
    if (c := contracts.get(ROLE_HOUSEHOLD)) is not None:
        out["household_price"] = c.price_now
        if c.error:
            errors[ROLE_HOUSEHOLD] = c.error
        elif c.price_now is None:
            errors[ROLE_HOUSEHOLD] = f"Vertrags-Sensor {c.entity_id}: heute kein Arbeitspreis."
    if errors:
        out["contract_errors"] = errors
    return out
