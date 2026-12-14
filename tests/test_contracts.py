"""Contract-Tests: Vertrags-Sensoren für Arbeitspreis und feste Kosten (Spezifikation 7.4).

Grundlage ist der Vertrag des Sensors (Zustand, `energy_type`, `price_schedule`, `fixed_eur_year`) und die
Schnittstelle von `run_audits`/`Context`. Anlage: die synthetische Anlage aus tests/synthetic.py (10 Tage ab 05.01.2026).
"""

from __future__ import annotations

import json
import unittest

from audit_core import contracts as ct
from audit_core import cost as k1
from audit_core.context import Context
from audit_core.result import INFO, NOT_ASSESSABLE, CheckResult
from audit_core.runner import run_audits
from tests import synthetic as syn
from tests.test_long_term import BEFORE, STAT_DAY_KWH, stats

TZ = "Europe/Berlin"
SERIES = syn.series()
HP, HH = "sensor.contract_a", "sensor.contract_b"
MASTER_TARIFF = 0.99  # Stammdaten, die mit Vertrags-Sensor nie gelesen werden dürfen
MASTER = syn.MASTER | {"tariff_price": MASTER_TARIFF, "tariff_base_fee": 61.0, "meter_fee": 17.0,
                       "heat_pump_meter": "household_meter", "household_price": 0.88}


def raw(entity_id: str = HP, state="0.25", unit="€/kWh", schedule=None, fixed=100.0, energy_type="electricity",
        **attrs) -> dict:
    """Zustand und Attribute eines Vertrags-Sensors; `schedule=None` = ein Eintrag weit vor dem Fenster."""
    if schedule is None:
        schedule = [{"valid_from": "2020-01-01", "energy_price_eur_kwh": 0.25,
                      "fixed_eur_year": 100.0}]
    attributes = {"unit_of_measurement": unit, "energy_type": energy_type, "price_schedule": schedule,
                  "fixed_eur_year": fixed} | attrs
    attributes = {k: v for k, v in attributes.items() if v is not ...}
    return {"entity_id": entity_id, "state": state, "attributes": attributes}


def entry(day: str, price, fixed=100.0) -> dict:
    return {"valid_from": day, "energy_price_eur_kwh": price, "fixed_eur_year": fixed}


def context(contracts=None, master=None, series=None, **kw) -> Context:
    return Context(series or SERIES, syn.START, syn.END, recorder_keep_days=10, long_term_days=None,
                   heater_kw=syn.HEATER_KW, master=MASTER if master is None else master, events=None, controls=None,
                   tz=TZ, contracts=contracts, **kw)


def report(contracts=None, series=None, master=None, statistics=None) -> dict:
    rep = run_audits(series or SERIES, syn.START, syn.END, recorder_keep_days=10, long_term_days=None,
                     heater_kw=syn.HEATER_KW, master=MASTER if master is None else master, events=syn.EVENTS,
                     controls={}, tz=TZ, audits=["cost"], contracts=contracts, statistics=statistics)
    return json.loads(json.dumps(rep, sort_keys=True, default=str))


def check(rep: dict, check_id: str) -> dict:
    return next(c for c in rep["audits"]["cost"]["checks"] if c["check_id"] == check_id)


class LoadTest(unittest.TestCase):
    """Prüfung des Vertrags (Spezifikation 7.4): jede Verletzung ergibt `error`, nie eine Ausnahme."""

    def test_valid_sensor(self):
        c = ct.load(raw(), HP)
        self.assertIsNone(c.error)
        self.assertEqual((c.price_now, c.fixed_eur_year), (0.25, 100.0))

    def test_cent_state_is_converted(self):
        self.assertAlmostEqual(ct.load(raw(state="31.5", unit="ct/kWh"), HP).price_now, 0.315)

    def test_unknown_state_means_no_price_today(self):
        c = ct.load(raw(state="unknown"), HP)
        self.assertEqual((c.error, c.price_now), (None, None))

    def test_zero_fixed_costs_are_valid(self):
        self.assertEqual(ct.load(raw(fixed=0), HP).fixed_eur_year, 0.0)

    def test_schedule_is_sorted_and_may_hold_null_values(self):
        c = ct.load(raw(schedule=[entry("2026-03-01", 0.3), entry("2025-01-01", None, None)]), HP)
        self.assertIsNone(c.error)
        self.assertEqual([d for d, _, _ in c.schedule], ["2025-01-01", "2026-03-01"])
        self.assertEqual(c.schedule[0][1:], (None, None))

    def test_violations_give_reason_with_entity(self):
        cases = {
            "nicht gefunden": None,
            "nicht verfügbar": raw(state="unavailable"),
            "energy_type": raw(energy_type="gas"),
            "Einheit": raw(unit="€/MWh"),
            "kein Arbeitspreis": raw(state="abc"),
            "price_schedule": raw(schedule="x"),
            "Eintrag 1: kein Objekt": raw(schedule=["x"]),
            "ISO-Datum": raw(schedule=[entry("01.02.2026", 0.2)]),
            "keine Zahl ≥ 0": raw(schedule=[entry("2026-01-01", "teuer")]),
            "doppelt": raw(schedule=[entry("2026-01-01", 0.2), entry("2026-01-01", 0.3)]),
            "fixed_eur_year fehlt": raw(fixed=...),
            "fixed_eur_year fehlt oder ist keine Zahl": raw(fixed=-1.0),
        }
        for reason, sensor in cases.items():
            with self.subTest(reason):
                c = ct.load(sensor, HP)
                self.assertIn(reason, c.error or "")
                self.assertIn(HP, c.error)
                self.assertIsNone(c.price_now)

    def test_bool_and_nan_are_not_numbers(self):
        for bad in (True, float("nan"), float("inf")):
            self.assertIn("keine Zahl", ct.load(raw(schedule=[entry("2026-01-01", bad)]), HP).error)

    def test_price_on_uses_entry_valid_on_that_day(self):
        c = ct.load(raw(schedule=[entry("2026-01-01", None), entry("2026-01-08", 0.20), entry("2026-01-10", 0.30)]),
                    HP)
        prices = [c.price_on(d) for d in ("2025-12-31", "2026-01-01", "2026-01-07", "2026-01-08", "2026-01-09",
                                          "2026-01-10", "2027-01-01")]
        self.assertEqual(prices, [None, None, None, 0.20, 0.20, 0.30, 0.30])

    def test_load_all_ignores_other_roles_and_missing_entity(self):
        loaded = ct.load_all({ct.ROLE_HEAT_PUMP: raw(), ct.ROLE_HOUSEHOLD: {"entity_id": HH}, "price_signal": raw(),
                              "x": None})
        self.assertEqual(set(loaded), {ct.ROLE_HEAT_PUMP, ct.ROLE_HOUSEHOLD})
        self.assertIn("nicht gefunden", loaded[ct.ROLE_HOUSEHOLD].error)
        self.assertEqual(ct.load_all(None), {})


class PricePerDayTest(unittest.TestCase):
    """Arbeitspreis je Tag aus der Preisliste, auch für Statistik-Tage und Tage im Fenster."""

    def test_stichtag_inside_window_changes_price_from_that_day(self):
        schedule = [entry("2020-01-01", 0.20), entry("2026-01-09", 0.30)]
        ctx = context({ct.ROLE_HEAT_PUMP: raw(schedule=schedule)})
        rows = {r["day"]: r["electricity_kwh"] for r in ctx.daily_rows_window}
        self.assertEqual(len(rows), 10)
        for day, kwh in rows.items():
            self.assertAlmostEqual(ctx.day_costs[day], kwh * (0.20 if day < "2026-01-09" else 0.30), msg=day)

    def test_statistic_days_use_price_of_their_day(self):
        schedule = [entry("2020-01-01", 0.20), entry(BEFORE[9], 0.30)]  # BEFORE ist absteigend: 10. Tag vor dem Fenster
        ctx = context({ct.ROLE_HEAT_PUMP: raw(schedule=schedule)}, statistics=stats())
        self.assertEqual(len(ctx.statistic_rows), len(BEFORE))
        for r in ctx.statistic_rows:
            expected = STAT_DAY_KWH * (0.20 if r["day"] < BEFORE[9] else 0.30)
            self.assertAlmostEqual(ctx.day_costs[r["day"]], expected, msg=r["day"])

    def test_master_tariff_is_not_read(self):
        ctx = context({ct.ROLE_HEAT_PUMP: raw()})
        self.assertNotIn(MASTER_TARIFF, [round(c / r["electricity_kwh"], 2) for r in ctx.daily_rows_window
                                        if (c := ctx.day_costs[r["day"]]) is not None])
        self.assertEqual(ctx.master["tariff_price"], 0.25)

    def test_days_before_first_price_have_no_cost_and_reason(self):
        schedule = [entry("2026-01-05", None), entry("2026-01-12", 0.30)]
        ctx = context({ct.ROLE_HEAT_PUMP: raw(schedule=schedule)})
        costs = ctx.day_costs
        self.assertTrue(all(costs[d] is None for d in ("2026-01-05", "2026-01-11")))
        self.assertTrue(all(costs[d] is not None for d in ("2026-01-12", "2026-01-14")))
        self.assertIn("12.01.2026", ctx.price_note)
        k = check(report({ct.ROLE_HEAT_PUMP: raw(schedule=schedule)}), "K1")
        self.assertEqual(k["verdict"], NOT_ASSESSABLE)
        self.assertIn("12.01.2026", k["text"])

    def test_k2_details_mean_price_from_contract_days(self):
        schedule = [entry("2020-01-01", 0.20), entry("2026-01-10", 0.40)]
        ctx = context({ct.ROLE_HEAT_PUMP: raw(schedule=schedule)}, statistics=stats())
        rows = ctx.year_rows
        expected = sum(ctx.day_costs[r["day"]] for r in rows) / sum(r["electricity_kwh"] for r in rows)
        k2 = check(report({ct.ROLE_HEAT_PUMP: raw(schedule=schedule)}, statistics=stats()), "K2")
        self.assertEqual(k2["verdict"], INFO)
        self.assertAlmostEqual(k2["details"]["mean_price_ct"], 100 * expected, delta=0.1)


class AnnualCostUnpricedDaysTest(unittest.TestCase):
    """K2 rechnet mit Vertrags-Sensor nur über Tage mit Preis; die ausgelassenen Tage stehen im Text (7.4)."""

    def test_days_before_first_price_are_left_out_and_counted(self):
        contracts = {ct.ROLE_HEAT_PUMP: raw(schedule=[entry(BEFORE[9], 0.30)])}  # 10 Statistik-Tage davor ohne Preis
        k2 = check(report(contracts, statistics=stats()), "K2")
        self.assertEqual(k2["verdict"], INFO)
        self.assertEqual(k2["details"]["days_without_price"], 10)
        self.assertEqual(k2["details"]["days"], 20)  # 10 Statistik-Tage + 10 Tage im Fenster
        self.assertIn("10 Tage vor Vertragsbeginn nicht eingerechnet", k2["text"])
        self.assertAlmostEqual(k2["details"]["mean_price_ct"], 30.0, delta=0.05)

    def test_all_days_priced_gives_zero_and_no_text(self):
        k2 = check(report({ct.ROLE_HEAT_PUMP: raw()}, statistics=stats()), "K2")
        self.assertEqual((k2["verdict"], k2["details"]["days_without_price"]), (INFO, 0))
        self.assertNotIn("Vertragsbeginn", k2["text"])

    def test_too_few_remaining_days_stay_not_assessable(self):
        contracts = {ct.ROLE_HEAT_PUMP: raw(schedule=[entry("2026-01-12", 0.30)])}
        k2 = check(report(contracts), "K2")  # 3 Tage mit Preis, 7 ohne
        self.assertEqual(k2["verdict"], NOT_ASSESSABLE)
        self.assertIn("7 Tage vor Vertragsbeginn nicht eingerechnet", k2["text"])

    def test_k1_and_timeline_unchanged(self):
        contracts = {ct.ROLE_HEAT_PUMP: raw(schedule=[entry("2026-01-12", 0.30)])}
        self.assertEqual(check(report(contracts), "K1")["verdict"], NOT_ASSESSABLE)
        self.assertIn("12.01.2026", check(report(contracts), "K1")["text"])

    def test_skipping_only_with_usable_contract_without_price_signal(self):
        self.assertTrue(context({ct.ROLE_HEAT_PUMP: raw()}).skip_unpriced_days)
        self.assertFalse(context({ct.ROLE_HEAT_PUMP: raw(state="unavailable")}).skip_unpriced_days)
        self.assertFalse(context({ct.ROLE_HEAT_PUMP: raw()}, series=SERIES | {"price_signal": [(syn.START, 0.4)]})
                         .skip_unpriced_days)
        self.assertFalse(context().skip_unpriced_days)

    def test_without_contract_unpriced_days_still_block_k2(self):
        rows = [{"day": f"2026-02-{d:02d}", "electricity_kwh": 10.0, "heat_kwh": 30.0} for d in range(1, 15)]
        costs = {r["day"]: None for r in rows}
        r = k1.check_annual_cost(rows, [(0, 0.0)], costs, {"heating_degree_days": 3500}, TZ, 0)
        self.assertEqual(r.verdict, NOT_ASSESSABLE)
        self.assertIn("Stammdaten fehlen", r.text)


class FixedCostsTest(unittest.TestCase):
    def test_fixed_costs_come_from_contract_and_count_as_own_meter(self):
        fixed = k1.fixed_costs(context({ct.ROLE_HEAT_PUMP: raw(fixed=250.0)}).master, 5000.0)
        self.assertEqual((fixed["eur_per_year"], fixed["missing"], fixed["eur_per_kwh"]), (250.0, [], 0.05))

    def test_zero_fixed_costs(self):
        fixed = context({ct.ROLE_HEAT_PUMP: raw(fixed=0)}).fixed_costs
        self.assertEqual((fixed["eur_per_year"], fixed["eur_per_kwh"]), (0, 0.0))

    def test_master_fees_and_meter_are_not_read(self):
        ctx = context({ct.ROLE_HEAT_PUMP: raw(fixed=250.0)})  # Stammdaten: Haushaltszähler, 61 € + 17 €
        self.assertEqual(ctx.fixed_costs["eur_per_year"], 250.0)

    def test_without_role_master_fixed_costs_apply(self):
        self.assertEqual(context().fixed_costs["eur_per_year"], 0.0)  # Haushaltszähler der Stammdaten
        own = MASTER | {"heat_pump_meter": "separate_meter"}
        self.assertEqual(context(master=own).fixed_costs["eur_per_year"], 78.0)


class HouseholdTest(unittest.TestCase):
    def test_household_price_is_current_contract_price(self):
        ctx = context({ct.ROLE_HOUSEHOLD: raw(HH, state="0.31", fixed=60.0)}, price_refs=[])
        self.assertEqual(ctx.master["household_price"], 0.31)
        ref = next(r for r in ctx.price_refs if r["id"] == "master:household_price")
        self.assertEqual(ref["series"], [(0.0, 0.31)])

    def test_household_price_in_cent_state(self):
        ctx = context({ct.ROLE_HOUSEHOLD: raw(HH, state="31", unit="ct/kWh")})
        self.assertAlmostEqual(ctx.master["household_price"], 0.31)

    def test_unusable_household_sensor_gives_no_reference_and_k3_reason(self):
        contracts = {ct.ROLE_HOUSEHOLD: raw(HH, state="unavailable")}
        ctx = context(contracts, price_refs=[])
        self.assertIsNone(ctx.master["household_price"])
        self.assertEqual(ctx.price_refs, [])
        k3 = check(report(contracts), "K3")
        self.assertEqual(k3["verdict"], NOT_ASSESSABLE)
        self.assertIn(HH, k3["text"])
        self.assertIn("nicht ersatzweise", k3["text"])

    def test_unknown_state_of_household_contract_is_reported(self):
        ctx = context({ct.ROLE_HOUSEHOLD: raw(HH, state="unknown")})
        self.assertIn("kein Arbeitspreis", ctx.tariff_note)

    def test_k3_compares_contract_prices(self):
        annual = CheckResult("K2", "annual_cost", INFO, details={"electricity_kwh": 5000.0})
        ctx = context({ct.ROLE_HEAT_PUMP: raw(state="0.25", fixed=100.0), ct.ROLE_HOUSEHOLD: raw(HH, state="0.30")})
        r = k1.check_tariff(annual, ctx.master, False, ctx.tariff_note)
        self.assertEqual(r.value, round((0.30 - 0.25) * 5000 - 100))


class PrecedenceAndErrorsTest(unittest.TestCase):
    def test_price_signal_wins_for_energy_price_but_fixed_costs_stay_from_contract(self):
        series = SERIES | {"price_signal": [(syn.START, 0.40)]}
        with_contract = context({ct.ROLE_HEAT_PUMP: raw(state="0.10", fixed=250.0)}, series=series)
        plain = context(master=MASTER | {"tariff_price": 0.10}, series=series)
        self.assertEqual(with_contract.day_costs, plain.day_costs)
        self.assertTrue(all(v is not None for v in with_contract.day_costs.values()))
        self.assertEqual(with_contract.fixed_costs["eur_per_year"], 250.0)
        self.assertIsNone(with_contract.price_note)

    def test_unusable_sensor_gives_no_cost_and_no_fallback(self):
        for sensor in ({"entity_id": HP}, raw(state="unavailable"), raw(energy_type="gas"), raw(unit="€/MWh"),
                       raw(schedule=None, fixed=...)):
            with self.subTest(sensor):
                contracts = {ct.ROLE_HEAT_PUMP: sensor}
                ctx = context(contracts)
                self.assertTrue(ctx.day_costs and all(v is None for v in ctx.day_costs.values()))
                self.assertIsNone(ctx.master["tariff_price"])
                self.assertEqual(ctx.fixed_costs["missing"], ["heat_pump_contract"])
                rep = report(contracts)
                for check_id in ("K1", "K3"):
                    c = check(rep, check_id)
                    self.assertEqual(c["verdict"], NOT_ASSESSABLE, check_id)
                    self.assertIn(HP, c["text"])
                    self.assertIn("nicht ersatzweise", c["text"])
                self.assertTrue(all(d["cost"]["verdict"] == NOT_ASSESSABLE for d in rep["timeline"]["days"]))

    def test_unusable_sensor_wins_over_price_signal(self):
        series = SERIES | {"price_signal": [(syn.START, 0.40)]}
        ctx = context({ct.ROLE_HEAT_PUMP: raw(state="unavailable")}, series=series)
        self.assertTrue(all(v is None for v in ctx.day_costs.values()))

    def test_unusable_sensor_statistic_days_have_no_cost(self):
        ctx = context({ct.ROLE_HEAT_PUMP: raw(state="unavailable")}, statistics=stats())
        self.assertTrue(ctx.statistic_rows)
        self.assertTrue(all(ctx.day_costs[r["day"]] is None for r in ctx.statistic_rows))

    def test_unusable_sensor_k2_has_reason(self):
        rows = [{"day": f"2026-02-{d:02d}", "electricity_kwh": 10.0, "heat_kwh": 30.0} for d in range(1, 15)]
        outdoor = [(0, 0.0)]
        none = {r["day"]: None for r in rows}
        r = k1.check_annual_cost(rows, outdoor, none, {"heating_degree_days": 3500}, TZ, 0, price_note="Grund X.")
        self.assertEqual((r.verdict, r.text), (NOT_ASSESSABLE, "Grund X."))


class WithoutRolesTest(unittest.TestCase):
    """Ohne Vertrags-Rollen bleibt alles wie vorher (Stammdaten „Kosten“)."""

    def test_no_contracts_equal_empty_and_unrelated(self):
        base = report()
        self.assertEqual(report({}), base)
        self.assertEqual(report({"price_signal": raw()}), base)

    def test_master_prices_still_apply(self):
        ctx = context()
        self.assertEqual(ctx.master, MASTER)
        self.assertEqual({d: round(c / r["electricity_kwh"], 3) for r in ctx.daily_rows_window
                          if (c := ctx.day_costs[d := r["day"]]) is not None}.popitem()[1], MASTER_TARIFF)

    def test_check_tariff_without_note_unchanged(self):
        annual = CheckResult("K2", "annual_cost", INFO, details={"electricity_kwh": 5000.0})
        master = {"heat_pump_meter": "separate_meter", "tariff_price": 0.25, "household_price": 0.28,
                  "tariff_base_fee": 100.0, "meter_fee": 0.0}
        self.assertEqual(k1.check_tariff(annual, master, False).value, k1.check_tariff(annual, master, False, None).value)


if __name__ == "__main__":
    unittest.main()
