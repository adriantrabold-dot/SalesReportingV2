"""Click-Dummy: Sales Pipeline & MEDDPICC Dashboard (Neoception AXON).

Reiner UX-Prototyp mit synthetischen Mock-Daten. Keine echte Datenbank, kein
Excel-Parsing, kein Matching -- alles hier ist Darstellung, um Informations-
architektur, Navigation und Visualisierungen zu validieren.

Start: streamlit run app.py
"""

import streamlit as st
import pandas as pd

from mock_data import generate_opportunities, COMPONENTS, MAX_GRADE, CURRENT_Q_START, CURRENT_Q_END
from theme import inject as inject_theme, STATUS_COLORS
from filters import render_global_filters
from components import (
    kpi_bar, focus_card, compact_table, meddpicc_heatmap,
    probability_vs_meddpicc_scatter, pipeline_risk_chart, change_summary,
    data_quality_widget, status_badge_html, stage_funnel_chart, stage_cluster_view,
)

st.set_page_config(page_title="AXON Sales Pipeline", layout="wide", page_icon="📊")
inject_theme()

if "opportunities" not in st.session_state:
    st.session_state.opportunities = generate_opportunities()
if "nav" not in st.session_state:
    st.session_state.nav = "Überblick"
if "selected_opty_id" not in st.session_state:
    st.session_state.selected_opty_id = None

opportunities = st.session_state.opportunities


def go_to_detail(opty_id):
    st.session_state.selected_opty_id = opty_id
    st.session_state.nav = "Opportunity-Detail"
    st.rerun()


# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### 📊 AXON Sales Pipeline")
    st.caption("Click-Dummy · synthetische Daten · Version 0.2")
    nav_options = ["Überblick", "Management-Überblick", "Opportunity-Detail", "Scorecards & Matching"]
    st.session_state.nav = st.radio(
        "Navigation", nav_options,
        index=nav_options.index(st.session_state.nav) if st.session_state.nav in nav_options else 0,
        label_visibility="collapsed",
    )
    st.divider()
    st.caption(f"Laufendes Quartal: {CURRENT_Q_START.strftime('%d.%m.')} – {CURRENT_Q_END.strftime('%d.%m.%Y')}")
    st.divider()
    time_start, time_end, threshold_pct = render_global_filters()
    st.divider()
    st.markdown("**Weitere Filter (nur Überblick/Tabelle)**")
    matched_all = [o for o in opportunities if o["opty_id"]]
    responsibles = sorted(set(o["responsible"] for o in matched_all))
    f_responsible = st.multiselect("Responsible", responsibles)
    f_status = st.multiselect("MEDDPICC Status", list(STATUS_COLORS.keys()))
    f_strategic = st.checkbox("Nur strategisch wichtig")
    f_has_scorecard = st.checkbox("Nur mit Scorecard")


def apply_filters(opps):
    result = opps
    if f_responsible:
        result = [o for o in result if o["responsible"] in f_responsible]
    if f_status:
        result = [o for o in result if o["meddpicc_status"] in f_status]
    if f_strategic:
        result = [o for o in result if o["strategically_important"]]
    if f_has_scorecard:
        result = [o for o in result if o["has_scorecard"]]
    return result


matched_opps = apply_filters([o for o in opportunities if o["opty_id"]])
focus_opps = [o for o in matched_opps if o["is_focus_quarter"] or o["strategically_important"]]
rest_opps = [o for o in matched_opps if o not in focus_opps]


# ======================================================================
# SEITE 1: ÜBERBLICK
# ======================================================================
def render_overview():
    st.title("Management Dashboard")
    st.caption("Überblick über die gesamte Sales-Pipeline und ihre MEDDPICC-Qualifizierung.")

    st.markdown("#### KPI Summary")
    kpi_bar(matched_opps)
    st.divider()

    col_main, col_side = st.columns([2.4, 1])

    with col_main:
        st.markdown(f"#### ⭐ Focus Opportunities ({len(focus_opps)})")
        st.caption("Close Date im laufenden Quartal ODER manuell als strategisch wichtig markiert.")
        if not focus_opps:
            st.info("Keine Fokus-Opportunities für die aktuelle Filterauswahl.")
        for o in sorted(focus_opps, key=lambda x: x["close_date"]):
            focus_card(o, key_prefix="focus", on_select=go_to_detail)

        st.markdown(f"#### Übrige Opportunities ({len(rest_opps)})")
        compact_table(rest_opps, on_select=go_to_detail)

    with col_side:
        st.markdown("#### Management Attention")
        st.caption("Was hat sich seit dem letzten Stand verändert?")
        change_summary(matched_opps)
        st.divider()
        st.markdown("#### Datenqualität")
        data_quality_widget(opportunities)

    st.divider()
    hc1, hc2 = st.columns([1.3, 1])
    with hc1:
        st.markdown("#### MEDDPICC Heatmap")
        st.caption("Normalisierte Scores je Komponente – wo liegen die Pipeline-weiten Schwächen?")
        meddpicc_heatmap(matched_opps)
    with hc2:
        st.markdown("#### Forecast Risk")
        st.caption("CRM Probability vs. MEDDPICC-Qualität")
        probability_vs_meddpicc_scatter(matched_opps)

    st.markdown("#### Pipeline Risk")
    st.caption("Revenue je MEDDPICC-Status – Opportunities ohne Scorecard separat ausgewiesen.")
    pipeline_risk_chart(matched_opps)


# ======================================================================
# SEITE 2: MANAGEMENT-ÜBERBLICK (für Delivery / Top Management)
# ======================================================================
def render_management_overview():
    st.title("Management-Überblick")
    st.caption(
        "Vereinfachte Pipeline-Sicht nach Sales Stage – für Kollegen, die nicht tief im "
        "Sales-Detailprozess stecken, aber von Vertriebsinformationen abhängig sind."
    )
    st.markdown(
        '<div class="axon-alert axon-alert-info">ℹ️ Sales Stage wird aktuell aus der CRM Probability '
        "abgeleitet (kein direktes Stage-Feld im Master-Export vorhanden). Sobald ein Export mit "
        "echtem Stage-Feld existiert, löst dieser die Ableitung ab.</div>",
        unsafe_allow_html=True,
    )

    kpi_bar(matched_opps)
    st.divider()

    merged = not st.toggle("Alle 6 Sales Stages einzeln anzeigen (statt zusammengefasst)", value=False)

    st.markdown("#### Pipeline nach Sales Stage")
    st.caption(
        f"🔴 markiert Opportunities, deren Close Date im gewählten Zeitraum "
        f"({time_start.strftime('%d.%m.%Y')} – {time_end.strftime('%d.%m.%Y')}) liegt, "
        f"aber deren MEDDPICC-Wert unter dem Schwellenwert von {threshold_pct}% liegt."
    )
    stage_cluster_view(matched_opps, merged, time_start, time_end, threshold_pct, on_select=go_to_detail)

    st.divider()
    st.markdown("#### Pipeline Funnel")
    weighting_label = st.radio(
        "Gewichtung",
        ["CRM-gewichtet (Revenue × CRM Probability)", f"MEDDPICC-gefiltert (nur Opportunities ≥ {threshold_pct}%)"],
        horizontal=True,
    )
    mode = "crm" if weighting_label.startswith("CRM") else "meddpicc"
    stage_funnel_chart(matched_opps, mode, threshold_pct)


# ======================================================================
# SEITE 3: OPPORTUNITY-DETAIL
# ======================================================================
def render_detail():
    st.title("Opportunity Detail")

    ids = [o["opty_id"] for o in opportunities if o["opty_id"]]
    labels = {o["opty_id"]: f"{o['account_name']} — {o['opty_name']}" for o in opportunities if o["opty_id"]}
    if st.session_state.selected_opty_id not in ids:
        st.session_state.selected_opty_id = ids[0]

    selected = st.selectbox(
        "Opportunity auswählen",
        ids,
        format_func=lambda x: labels[x],
        index=ids.index(st.session_state.selected_opty_id),
    )
    st.session_state.selected_opty_id = selected
    opp = next(o for o in opportunities if o["opty_id"] == selected)

    # --- Header ---
    st.markdown("#### Opportunity Header")
    h1, h2, h3, h4 = st.columns(4)
    h1.metric("Account", opp["account_name"])
    h1.caption(f"Opty ID: {opp['opty_id']}")
    h2.metric("Responsible", opp["responsible"])
    h2.caption(f"Close Date: {opp['close_date'].strftime('%d.%m.%Y')}")
    h3.metric("Revenue", f"{opp['revenue']:,.0f} €")
    h3.caption(f"Expected: {opp['expected_revenue']:,.0f} €")
    h4.metric("CRM Probability", f"{opp['probability']}%")
    h4.markdown(status_badge_html(opp["meddpicc_status"]), unsafe_allow_html=True)

    star_label = "⭐ Als strategisch wichtig entfernen" if opp["strategically_important"] else "☆ Als strategisch wichtig markieren"
    if st.button(star_label, key="detail_star"):
        opp["strategically_important"] = not opp["strategically_important"]
        st.rerun()

    st.divider()

    # --- MEDDPICC Breakdown ---
    st.markdown("#### MEDDPICC Breakdown")
    if not opp["component_scores"]:
        st.info("Für diese Opportunity liegt noch keine Scorecard vor.")
    else:
        grade = opp["meddpicc_grade"]
        st.markdown(f"**Gesamt-Grade: {grade} / {MAX_GRADE}** ({grade/MAX_GRADE:.0%}) — {status_badge_html(opp['meddpicc_status'])}", unsafe_allow_html=True)
        bcols = st.columns(4)
        for i, (name, cmax) in enumerate(COMPONENTS):
            val = opp["component_scores"][name]
            pct = val / cmax
            color = "#00A587" if pct >= 0.66 else ("#F77039" if pct >= 0.33 else "#D64545")
            with bcols[i % 4]:
                st.markdown(f"**{name}**")
                st.progress(pct, text=f"{val} / {cmax}")

        st.markdown("###### Kriterien (Beispiel)")
        st.caption(f"Größter Gap aktuell: **{opp['biggest_gap_component']}**")
        example_criteria = [
            {"Kriterium": "Champion vorhanden?", "Bewertung": "1 – Ja, inkl. Beziehung",
             "Kommentar": "Ansprechpartner identifiziert, Einfluss auf Entscheidung noch unklar",
             "Next Action": "Rolle im Buying Center verifizieren"},
            {"Kriterium": "Roadmap transparent?", "Bewertung": "0 – kein zeitliches Commitment",
             "Kommentar": "Kunde nennt keinen verbindlichen Zeitrahmen",
             "Next Action": "Verbindlichen Entscheidungszeitpunkt erfragen"},
        ]
        st.dataframe(pd.DataFrame(example_criteria), hide_index=True, width='stretch')

    st.divider()

    # --- Historischer Verlauf ---
    st.markdown("#### Scorecard History")
    if not opp["history"]:
        st.caption("Für diese Opportunity liegt nur ein einziger Scorecard-Stand vor — keine Zeitreihe darstellbar.")
    else:
        hist_df = pd.DataFrame([{"Datum": h["date"], "MEDDPICC Grade": h["grade"]} for h in opp["history"]])
        st.line_chart(hist_df.set_index("Datum"), height=220)

        st.markdown("###### Veränderung gegenüber der Vorversion")
        prev, curr = opp["history"][-2], opp["history"][-1]
        delta_grade = curr["grade"] - prev["grade"]
        st.markdown(f"**MEDDPICC Grade: {prev['grade']} → {curr['grade']} ({delta_grade:+d})**")
        changed = []
        for name, _ in COMPONENTS:
            d = curr["scores"][name] - prev["scores"][name]
            if d != 0:
                changed.append(f"- {name}: {prev['scores'][name]} → {curr['scores'][name]} ({d:+d})")
        if changed:
            st.markdown("\n".join(changed))
        else:
            st.caption("Keine Veränderung der Einzelkomponenten in der letzten Version.")


# ======================================================================
# SEITE 3: SCORECARDS & MATCHING
# ======================================================================
def render_scorecards():
    st.title("Scorecards & Matching")
    st.caption("Coverage der Pipeline mit MEDDPICC-Scorecards und offene Matching-Probleme.")

    data_quality_widget(opportunities)
    st.divider()

    st.markdown("#### Opportunities ohne Scorecard")
    no_sc = [o for o in opportunities if o["opty_id"] and not o["has_scorecard"]]
    if no_sc:
        compact_table(no_sc, on_select=go_to_detail)
    else:
        st.caption("Alle Opportunities besitzen aktuell eine Scorecard.")

    st.divider()

    st.markdown("#### Matching-Probleme")
    unmatched = [o for o in opportunities if o["opty_id"] is None]
    if not unmatched:
        st.caption("Keine offenen Matching-Probleme.")
    for o in unmatched:
        status_txt = "kein eindeutiges Match gefunden" if o["match_status"] == "unmatched_no_candidate" else "mehrdeutig – mehrere Kandidaten möglich"
        st.markdown(
            f'<div class="axon-alert axon-alert-info">'
            f'<strong>{o["raw_opportunity_name"]}</strong> ({o["account_name"]}) — {status_txt}. '
            f'MEDDPICC Grade laut Scorecard: {o["meddpicc_grade"]}/{MAX_GRADE}.'
            f'</div>',
            unsafe_allow_html=True,
        )
        with st.expander("Manuell zuordnen (simuliert)"):
            candidates = [f"{x['account_name']} — {x['opty_name']}" for x in opportunities if x["opty_id"]]
            st.selectbox("Passende Opportunity wählen", candidates, key=f"match_{o['raw_opportunity_name']}")
            st.button("Zuordnung bestätigen (nur UI-Simulation)", key=f"confirm_{o['raw_opportunity_name']}")


# ---------- Router ----------
if st.session_state.nav == "Überblick":
    render_overview()
elif st.session_state.nav == "Management-Überblick":
    render_management_overview()
elif st.session_state.nav == "Opportunity-Detail":
    render_detail()
else:
    render_scorecards()
