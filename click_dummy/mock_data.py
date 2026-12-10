"""Synthetische Mock-Daten für den Click-Dummy.
Keine echte Persistenz, keine echte Business-Logik -- nur plausible B2B-Beispieldaten,
um das UX-Konzept zu validieren.
"""

from datetime import date, timedelta
import random

COMPONENTS = [
    ("Metrics", 6),
    ("Economic Buyer", 4),
    ("Decision Criteria", 6),
    ("Decision Process", 6),
    ("Paperwork", 4),
    ("Implicate the Pain", 4),
    ("Champion", 6),
    ("Competition", 6),
]
COMPONENT_MAX = dict(COMPONENTS)
MAX_GRADE = sum(m for _, m in COMPONENTS)  # 42


def classify_status(grade):
    if grade <= 10:
        return "Unqualified"
    if grade <= 21:
        return "At Risk"
    if grade <= 31:
        return "Progressing / Validating"
    return "High Probability"


STATUS_COLORS = {
    "Unqualified": "#D64545",
    "At Risk": "#F77039",
    "Progressing / Validating": "#8D3CC6",
    "High Probability": "#00A587",
    "Ohne Scorecard": "#9AA0AC",
}

ACCOUNTS = [
    "Rheinmetall Baumaschinen GmbH", "Vosskuhl Elektrotechnik", "Nordwind Logistik AG",
    "Kessler Maschinenbau", "BAUER Sondermaschinen", "Falkenstein Robotics",
    "Dornhof Industrietechnik", "Tellner Antriebssysteme", "Waldmann Sensorik",
    "Hagedorn Automation", "Kupfer & Stein Fertigungstechnik", "Lindenmeyer Group",
    "Achterberg Präzisionsteile", "Sturmwald Energietechnik", "Reinhardt Werkzeugbau",
    "Brenner Systemtechnik", "Neumann Industrieservice", "Grunwald Verpackungstechnik",
]

RESPONSIBLES = ["AGRUENER", "LSCHULTE", "MFISCHER", "TWEBER"]

PRODUCTS = ["DTI Full Licence", "DTI Subscription", "DPP Package", "MVP Package",
            "OnPrem Rollout", "Digital Twin Suite", "Asset Analytics Add-on"]

TODAY = date(2026, 8, 8)

# --- Sales Stage aus Probability abgeleitet (kein Stage-Feld in der Master-Datei vorhanden) ---
# Kaskadierende Buckets: 0% und 100% sind eigene Terminal-Zustaende, alles dazwischen
# faellt in den kleinsten Bucket, dessen genannter Schwellenwert >= Probability ist.
SALES_STAGE_THRESHOLDS = [
    (10, "Evaluation"),
    (20, "Relationship Investigation"),
    (30, "Solution"),
    (50, "Quotation"),
    (80, "Negotiation"),
    (100, "Negotiation"),  # 80% < p < 100% faellt noch in Negotiation, kein eigener Bucket
]

STAGE_ORDER = ["Evaluation", "Relationship Investigation", "Solution",
               "Quotation", "Negotiation", "Closed"]

# Standard-Clusterung (Kap. US2): erste drei Stufen zusammengefasst
STAGE_CLUSTER_MAP = {
    "Evaluation": "Evaluation – Solution",
    "Relationship Investigation": "Evaluation – Solution",
    "Solution": "Evaluation – Solution",
    "Quotation": "Quotation",
    "Negotiation": "Negotiation",
    "Closed": "Closed",
}
CLUSTER_ORDER_MERGED = ["Evaluation – Solution", "Quotation", "Negotiation", "Closed"]
CLUSTER_ORDER_FULL = STAGE_ORDER


def derive_sales_stage(probability):
    if probability is None:
        return None
    if probability == 0:
        return "Closed"  # Rejected/Cancelled
    if probability == 100:
        return "Closed"  # Won
    for threshold, stage in SALES_STAGE_THRESHOLDS:
        if probability <= threshold:
            return stage
    return None  # kann rechnerisch nicht vorkommen (Probability > 100)


def derive_close_subtype(probability):
    """Nur fuer Stage 'Closed' relevant: Won vs. Rejected."""
    if probability == 100:
        return "Won"
    if probability == 0:
        return "Rejected"
    return None


def _quarter_bounds(d: date):
    q_start_month = ((d.month - 1) // 3) * 3 + 1
    start = date(d.year, q_start_month, 1)
    end_month = q_start_month + 2
    if end_month == 12:
        end = date(d.year, 12, 31)
    else:
        end = date(d.year, end_month + 1, 1) - timedelta(days=1)
    return start, end


CURRENT_Q_START, CURRENT_Q_END = _quarter_bounds(TODAY)


def _rand_component_scores(target_grade, rng):
    """Verteilt einen Ziel-Grade plausibel auf die 8 Komponenten."""
    scores = {}
    remaining = target_grade
    comps = COMPONENTS.copy()
    rng.shuffle(comps)
    for i, (name, cmax) in enumerate(comps):
        remaining_slots = len(comps) - i
        max_possible_rest = sum(m for n, m in comps[i + 1:])
        lo = max(0, remaining - max_possible_rest)
        hi = min(cmax, remaining)
        val = rng.randint(lo, hi) if hi >= lo else 0
        scores[name] = val
        remaining -= val
    return scores


def _history_for(target_grade, rng, n_versions):
    """Erzeugt eine plausible Historie, die auf target_grade zuläuft."""
    start_date = TODAY - timedelta(days=rng.choice([90, 105, 120]))
    steps = sorted(rng.sample(range(10, 100), n_versions - 1)) + [100]
    history = []
    prev_scores = {name: 0 for name, _ in COMPONENTS}
    for i, pct in enumerate(steps):
        grade_i = max(4, round(target_grade * pct / 100))
        d = start_date + timedelta(days=int((TODAY - start_date).days * pct / 100))
        scores_i = _rand_component_scores(grade_i, rng)
        # monoton steigend je Komponente, damit "Entwicklung" plausibel bleibt
        for name in scores_i:
            scores_i[name] = max(scores_i[name], prev_scores[name])
        prev_scores = scores_i
        history.append({"date": d, "grade": sum(scores_i.values()), "scores": scores_i})
    return history


def generate_opportunities(seed=42):
    rng = random.Random(seed)
    opportunities = []

    # Bewusst unterschiedliche Situationen vorgeben (Kap. 2 der Anforderung)
    plan = [
        # (grade_or_None, probability, revenue, close_in_quarter, n_history, strat_important)
        (None, 30, 42000, False, 0, False),   # ohne Scorecard
        (None, 55, 18500, True, 0, False),    # ohne Scorecard, aber im Quartal
        (8, 8, 24000, False, 0, False),       # Unqualified, Evaluation-Stage
        (16, 40, 65000, True, 0, False),      # At Risk, im Quartal
        (19, 70, 91000, True, 0, False),      # At Risk trotz hoher Probability -> Forecast-Risk!
        (27, 60, 48000, False, 3, False),     # Progressing, Historie vorhanden
        (30, 45, 33000, True, 0, True),       # Progressing, manuell strategisch wichtig
        (38, 80, 120000, True, 4, True),      # High Probability, im Quartal, strategisch wichtig
        (35, 85, 76000, False, 0, False),     # High Probability, hohe Probability, konsistent
        (13, 75, 55000, False, 0, False),     # At Risk trotz hoher Probability -> Forecast-Risk!
        (None, 25, 15000, False, 0, False),   # ohne Scorecard
        (24, 50, 29500, False, 0, False),     # Progressing
        (41, 90, 145000, True, 0, False),     # High Probability, Top-Deal im Quartal
        (11, 35, 21000, False, 0, False),     # At Risk
        (33, 65, 88000, False, 4, False),     # High Probability, Historie
        (6, 15, 9800, False, 0, False),       # Unqualified
        (29, 55, 41500, True, 0, True),       # Progressing, im Quartal, strategisch wichtig
        (20, 68, 62000, False, 0, False),     # At Risk trotz mittelhoher Probability
        (34, 100, 99000, False, 0, False),    # Closed / Won
        (12, 0, 54000, False, 0, False),      # Closed / Rejected
    ]

    for i, (grade, prob, revenue, in_quarter, n_hist, strat) in enumerate(plan):
        opty_id = f"1-{rng.choice('ABCDEFGHJKLMNPQRSTUVWXYZ')}{rng.randint(1000,9999)}"
        account = ACCOUNTS[i % len(ACCOUNTS)]
        product = rng.choice(PRODUCTS)
        opty_name = f"{account.split()[0].upper()}-1-{i+1}_{product.replace(' ', '_')}"
        responsible = RESPONSIBLES[i % len(RESPONSIBLES)]

        if in_quarter:
            span = (CURRENT_Q_END - CURRENT_Q_START).days
            close_date = CURRENT_Q_START + timedelta(days=rng.randint(0, span))
        else:
            # außerhalb des laufenden Quartals: entweder deutlich später oder in der Vergangenheit
            offset = rng.choice([-60, -30, 120, 150, 200])
            close_date = TODAY + timedelta(days=offset)

        create_date = close_date - timedelta(days=rng.randint(60, 400))
        expected_revenue = round(revenue * prob / 100)

        has_scorecard = grade is not None
        component_scores = None
        history = []
        last_scorecard_date = None
        if has_scorecard:
            component_scores = _rand_component_scores(grade, rng)
            if n_hist > 0:
                history = _history_for(grade, rng, n_hist)
                last_scorecard_date = history[-1]["date"]
            else:
                last_scorecard_date = TODAY - timedelta(days=rng.randint(3, 40))

        opp = {
            "opty_id": opty_id,
            "opty_name": opty_name,
            "account_name": account,
            "responsible": responsible,
            "status": "In Progress",
            "currency": "EUR",
            "create_date": create_date,
            "close_date": close_date,
            "probability": prob,
            "revenue": revenue,
            "expected_revenue": expected_revenue,
            "has_scorecard": has_scorecard,
            "meddpicc_grade": sum(component_scores.values()) if component_scores else None,
            "component_scores": component_scores,
            "history": history,
            "last_scorecard_date": last_scorecard_date,
            "strategically_important": strat,
            "match_status": "matched" if has_scorecard else "no_scorecard",
        }
        opportunities.append(opp)

    # zwei Scorecards mit Matching-Problemen simulieren (Kap. 3 der ursprünglichen Analyse)
    opportunities.append({
        "opty_id": None,
        "opty_name": None,
        "raw_opportunity_name": "GRUNWALD-2_Verpackungslinie_Retrofit",
        "account_name": "Grunwald Verpackungstechnik",
        "responsible": "MFISCHER",
        "status": None, "currency": "EUR",
        "create_date": None, "close_date": date(2026, 10, 15),
        "probability": None, "revenue": None, "expected_revenue": None,
        "has_scorecard": True,
        "meddpicc_grade": 19,
        "component_scores": _rand_component_scores(19, rng),
        "history": [], "last_scorecard_date": TODAY - timedelta(days=5),
        "strategically_important": False,
        "match_status": "unmatched_no_candidate",
    })
    opportunities.append({
        "opty_id": None,
        "opty_name": None,
        "raw_opportunity_name": "Tellner Antrieb Retrofit 2026",
        "account_name": "Tellner Antriebssysteme",
        "responsible": "TWEBER",
        "status": None, "currency": "EUR",
        "create_date": None, "close_date": date(2026, 9, 30),
        "probability": None, "revenue": None, "expected_revenue": None,
        "has_scorecard": True,
        "meddpicc_grade": 24,
        "component_scores": _rand_component_scores(24, rng),
        "history": [], "last_scorecard_date": TODAY - timedelta(days=2),
        "strategically_important": False,
        "match_status": "unmatched_ambiguous",
    })

    for opp in opportunities:
        opp["meddpicc_status"] = (
            classify_status(opp["meddpicc_grade"]) if opp["meddpicc_grade"] is not None
            else "Ohne Scorecard"
        )
        if opp["component_scores"]:
            gaps = {
                name: opp["component_scores"][name] / cmax
                for name, cmax in COMPONENTS
            }
            opp["biggest_gap_component"] = min(gaps, key=gaps.get)
        else:
            opp["biggest_gap_component"] = None
        # letzte Veränderung: simuliert (jüngstes Datum aus Historie oder Scorecard-Datum)
        if opp["history"]:
            opp["last_changed_at"] = opp["history"][-1]["date"]
        elif opp["last_scorecard_date"]:
            opp["last_changed_at"] = opp["last_scorecard_date"]
        else:
            opp["last_changed_at"] = opp["create_date"]
        opp["is_focus_quarter"] = (
            opp["close_date"] is not None
            and CURRENT_Q_START <= opp["close_date"] <= CURRENT_Q_END
        )
        opp["is_forecast_risk"] = (
            opp["probability"] is not None
            and opp["meddpicc_grade"] is not None
            and opp["probability"] >= 50
            and (opp["meddpicc_grade"] / MAX_GRADE) < 0.4
        )
        opp["sales_stage"] = derive_sales_stage(opp["probability"])
        opp["close_subtype"] = derive_close_subtype(opp["probability"]) if opp["probability"] is not None else None

    return opportunities
