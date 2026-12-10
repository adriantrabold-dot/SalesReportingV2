"""Globale Filter: Zeitraum (relativ, konfigurierbar) und MEDDPICC-Schwellenwert.
Beide wirken app-weit, nicht nur auf einer einzelnen Seite.
"""

from datetime import date, timedelta
import calendar
import streamlit as st

from mock_data import TODAY

DIRECTIONS = ["letzte", "diese", "nächste"]
UNITS = ["Woche", "Monat", "Quartal", "Jahr"]


def _add_months(d: date, months: int) -> date:
    month = d.month - 1 + months
    year = d.year + month // 12
    month = month % 12 + 1
    day = min(d.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def resolve_date_range(direction: str, unit: str, count: int, today: date = TODAY):
    """Loest (direction, unit, count) in ein konkretes (start, end)-Datumsintervall auf."""
    count = max(1, int(count))
    sign = {"letzte": -1, "diese": 0, "nächste": 1}[direction]

    if unit == "Woche":
        start_of_this = today - timedelta(days=today.weekday())
        if sign == 0:
            start = start_of_this
            end = start + timedelta(days=6)
        elif sign > 0:
            start = start_of_this + timedelta(weeks=1)
            end = start + timedelta(weeks=count) - timedelta(days=1)
        else:
            start = start_of_this - timedelta(weeks=count)
            end = start_of_this - timedelta(days=1)
        return start, end

    if unit == "Monat":
        start_of_this = today.replace(day=1)
        if sign == 0:
            start = start_of_this
            end = _add_months(start, 1) - timedelta(days=1)
        elif sign > 0:
            start = _add_months(start_of_this, 1)
            end = _add_months(start, count) - timedelta(days=1)
        else:
            start = _add_months(start_of_this, -count)
            end = start_of_this - timedelta(days=1)
        return start, end

    if unit == "Quartal":
        q_start_month = ((today.month - 1) // 3) * 3 + 1
        start_of_this = date(today.year, q_start_month, 1)
        if sign == 0:
            start = start_of_this
            end = _add_months(start, 3) - timedelta(days=1)
        elif sign > 0:
            start = _add_months(start_of_this, 3)
            end = _add_months(start, 3 * count) - timedelta(days=1)
        else:
            start = _add_months(start_of_this, -3 * count)
            end = start_of_this - timedelta(days=1)
        return start, end

    if unit == "Jahr":
        start_of_this = date(today.year, 1, 1)
        if sign == 0:
            start = start_of_this
            end = date(today.year, 12, 31)
        elif sign > 0:
            start = date(today.year + 1, 1, 1)
            end = date(today.year + count, 12, 31)
        else:
            start = date(today.year - count, 1, 1)
            end = date(today.year - 1, 12, 31)
        return start, end

    raise ValueError(f"Unbekannte Einheit: {unit}")


def _init_state():
    defaults = {
        "filter_direction_default": "diese",
        "filter_unit_default": "Quartal",
        "filter_count_default": 1,
        "filter_threshold_default": 75,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    if "filter_direction" not in st.session_state:
        st.session_state.filter_direction = st.session_state.filter_direction_default
    if "filter_unit" not in st.session_state:
        st.session_state.filter_unit = st.session_state.filter_unit_default
    if "filter_count" not in st.session_state:
        st.session_state.filter_count = st.session_state.filter_count_default
    if "filter_threshold" not in st.session_state:
        st.session_state.filter_threshold = st.session_state.filter_threshold_default


def render_global_filters():
    """Rendert die globalen Filter in der Sidebar. Gibt (start, end, threshold) zurueck."""
    _init_state()

    st.markdown("**Globaler Zeitraum-Filter**")
    st.caption("Wirkt auf die Kritisch-Markierung und die MEDDPICC-Funnel-Ansicht.")

    c1, c2 = st.columns(2)
    with c1:
        st.session_state.filter_direction = st.selectbox(
            "Richtung", DIRECTIONS,
            index=DIRECTIONS.index(st.session_state.filter_direction),
            key="w_direction",
        )
    with c2:
        st.session_state.filter_unit = st.selectbox(
            "Einheit", UNITS,
            index=UNITS.index(st.session_state.filter_unit),
            key="w_unit",
        )
    st.session_state.filter_count = st.number_input(
        "Anzahl Perioden", min_value=1, max_value=12,
        value=st.session_state.filter_count, key="w_count",
    )

    start, end = resolve_date_range(
        st.session_state.filter_direction, st.session_state.filter_unit, st.session_state.filter_count
    )
    st.caption(f"→ {start.strftime('%d.%m.%Y')} – {end.strftime('%d.%m.%Y')}")

    if st.button("Als Default speichern", key="save_time_default", help="Merkt sich diese Auswahl als künftigen Startwert (nur für diese Sitzung simuliert)."):
        st.session_state.filter_direction_default = st.session_state.filter_direction
        st.session_state.filter_unit_default = st.session_state.filter_unit
        st.session_state.filter_count_default = st.session_state.filter_count
        st.success("Als Default gespeichert.")

    st.markdown("**Globaler MEDDPICC-Schwellenwert**")
    st.session_state.filter_threshold = st.slider(
        "Ab wieviel % gilt eine Opportunity als ausreichend qualifiziert?",
        min_value=0, max_value=100, value=st.session_state.filter_threshold, step=5,
        key="w_threshold",
    )
    if st.button("Als Default speichern", key="save_threshold_default"):
        st.session_state.filter_threshold_default = st.session_state.filter_threshold
        st.success("Als Default gespeichert.")

    return start, end, st.session_state.filter_threshold
