"""Wiederverwendbare UI-Bausteine: KPI-Leiste, Status-Badge, Fokus-Card, Tabellen,
Heatmap, Scatter, Pipeline-Risk-Chart. Reine Darstellung, keine Business-Logik.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from mock_data import COMPONENTS, COMPONENT_MAX, MAX_GRADE
from theme import STATUS_COLORS


def status_badge_html(status: str) -> str:
    color = STATUS_COLORS.get(status, "#9AA0AC")
    return f'<span class="axon-badge" style="background:{color}">{status}</span>'


def kpi_bar(opportunities):
    total = len(opportunities)
    matched = [o for o in opportunities if o["opty_id"] is not None]
    with_scorecard = [o for o in matched if o["has_scorecard"]]
    avg_grade = (
        sum(o["meddpicc_grade"] for o in with_scorecard) / len(with_scorecard)
        if with_scorecard else 0
    )
    total_revenue = sum(o["revenue"] for o in matched if o["revenue"])
    weighted_revenue = sum(o["expected_revenue"] for o in matched if o["expected_revenue"])
    forecast_risk_count = sum(1 for o in matched if o["is_forecast_risk"])

    cols = st.columns(6)
    cols[0].metric("Opportunities", total)
    cols[1].metric("Mit Scorecard", f"{len(with_scorecard)}/{len(matched)}")
    cols[2].metric("Ø MEDDPICC Grade", f"{avg_grade:.1f} / {MAX_GRADE}")
    cols[3].metric("Pipeline (Revenue)", f"{total_revenue/1000:.0f} T€")
    cols[4].metric("Weighted Revenue", f"{weighted_revenue/1000:.0f} T€")
    cols[5].metric("Forecast-Risiken", forecast_risk_count,
                    help="Hohe CRM-Probability (≥50%), aber niedrige MEDDPICC-Qualifizierung (<40%)")


def _mini_bars_html(component_scores):
    if not component_scores:
        return ""
    parts = []
    for name, cmax in COMPONENTS:
        pct = component_scores[name] / cmax
        color = "#00A587" if pct >= 0.66 else ("#F77039" if pct >= 0.33 else "#D64545")
        parts.append(
            f'<div style="flex:1;margin-right:2px;" title="{name}: {component_scores[name]}/{cmax}">'
            f'<div class="axon-barwrap"><div class="axon-bar" style="width:{pct*100:.0f}%;background:{color};"></div></div>'
            f'</div>'
        )
    return f'<div style="display:flex;gap:2px;margin-top:6px;">{"".join(parts)}</div>'


def focus_card(opp, key_prefix, on_select):
    grade_txt = f"{opp['meddpicc_grade']}/{MAX_GRADE}" if opp["meddpicc_grade"] is not None else "–"
    gap_txt = opp["biggest_gap_component"] or "–"
    badges = status_badge_html(opp["meddpicc_status"])
    if opp["strategically_important"]:
        badges += ' <span class="axon-badge-outline">⭐ Strategisch wichtig</span>'
    if opp["is_focus_quarter"]:
        badges += ' <span class="axon-badge-outline">🗓️ Dieses Quartal</span>'
    if opp["is_forecast_risk"]:
        badges += ' <span class="axon-badge-outline" style="border-color:#F77039;color:#A64E20;background:rgba(247,112,57,0.12);">⚠️ Forecast-Risiko</span>'

    with st.container():
        st.markdown(
            f"""
            <div class="axon-card">
                <div class="axon-card-header">
                    <div>
                        <div class="axon-account">{opp['account_name']}</div>
                        <div class="axon-oppname">{opp['opty_name']}</div>
                    </div>
                    <div style="text-align:right;">{badges}</div>
                </div>
                <div style="display:flex; gap:22px; margin-top:8px; font-size:0.85rem;">
                    <div><span class="axon-caption">Close Date</span><br>{opp['close_date'].strftime('%d.%m.%Y')}</div>
                    <div><span class="axon-caption">Responsible</span><br>{opp['responsible']}</div>
                    <div><span class="axon-caption">Revenue</span><br>{opp['revenue']:,.0f} €</div>
                    <div><span class="axon-caption">CRM Probability</span><br>{opp['probability']}%</div>
                    <div><span class="axon-caption">MEDDPICC Grade</span><br>{grade_txt}</div>
                    <div><span class="axon-caption">Größter Gap</span><br>{gap_txt}</div>
                    <div><span class="axon-caption">Letzte Veränderung</span><br>{opp['last_changed_at'].strftime('%d.%m.%Y') if opp['last_changed_at'] else '–'}</div>
                </div>
                {_mini_bars_html(opp['component_scores'])}
            </div>
            """,
            unsafe_allow_html=True,
        )
        bcol1, bcol2, _ = st.columns([1, 1, 4])
        with bcol1:
            if st.button("Details ansehen", key=f"{key_prefix}_detail_{opp['opty_id']}"):
                on_select(opp["opty_id"])
        with bcol2:
            label = "⭐ Entfernen" if opp["strategically_important"] else "☆ Als wichtig markieren"
            if st.button(label, key=f"{key_prefix}_star_{opp['opty_id']}"):
                opp["strategically_important"] = not opp["strategically_important"]
                st.rerun()


def compact_table(opportunities, on_select):
    rows = []
    for o in opportunities:
        rows.append({
            "Account": o["account_name"],
            "Opportunity": o["opty_name"],
            "Opty ID": o["opty_id"],
            "Responsible": o["responsible"],
            "Close Date": o["close_date"],
            "Revenue": o["revenue"],
            "CRM Prob.": o["probability"],
            "MEDDPICC Grade": o["meddpicc_grade"],
            "Status": o["meddpicc_status"],
            "Scorecard": "✓" if o["has_scorecard"] else "–",
            "Größter Gap": o["biggest_gap_component"] or "–",
        })
    df = pd.DataFrame(rows)
    st.dataframe(
        df,
        width='stretch',
        hide_index=True,
        column_config={
            "Revenue": st.column_config.NumberColumn(format="%d €"),
            "CRM Prob.": st.column_config.NumberColumn(format="%d%%"),
            "Close Date": st.column_config.DateColumn(format="DD.MM.YYYY"),
        },
    )
    st.caption("Hinweis: Im Click-Dummy noch keine Zeilen-Klick-Navigation über st.dataframe – "
               "die Detailansicht wird über die Auswahl-Liste in „Opportunity-Detail“ erreicht.")


def meddpicc_heatmap(opportunities):
    scored = [o for o in opportunities if o["component_scores"] and o["opty_id"]]
    if not scored:
        st.info("Keine Opportunities mit Scorecard vorhanden.")
        return
    comp_names = [c[0] for c in COMPONENTS]
    z = []
    y_labels = []
    for o in scored:
        row = [o["component_scores"][name] / COMPONENT_MAX[name] for name in comp_names]
        z.append(row)
        y_labels.append(f"{o['account_name'][:22]}")
    avg_row = [sum(r[i] for r in z) / len(z) for i in range(len(comp_names))]
    z.append(avg_row)
    y_labels.append("⌀ Pipeline-Durchschnitt")

    fig = go.Figure(data=go.Heatmap(
        z=z, x=comp_names, y=y_labels,
        colorscale=[[0, "#F77039"], [0.5, "#EFEFEF"], [1, "#00A587"]],
        zmin=0, zmax=1,
        colorbar=dict(title="Score-Anteil", tickformat=".0%"),
        hovertemplate="%{y}<br>%{x}: %{z:.0%}<extra></extra>",
    ))
    fig.update_layout(
        height=max(320, 28 * len(y_labels)),
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(family="Raleway, sans-serif", color="#1B1D26"),
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(fig, width='stretch')


def probability_vs_meddpicc_scatter(opportunities):
    scored = [o for o in opportunities if o["meddpicc_grade"] is not None and o["opty_id"]]
    if not scored:
        st.info("Keine Opportunities mit Scorecard vorhanden.")
        return
    df = pd.DataFrame([{
        "Account": o["account_name"],
        "CRM Probability": o["probability"],
        "MEDDPICC %": round(o["meddpicc_grade"] / MAX_GRADE * 100, 1),
        "Revenue": o["revenue"],
        "Status": o["meddpicc_status"],
        "Forecast-Risiko": o["is_forecast_risk"],
    } for o in scored])

    fig = px.scatter(
        df, x="CRM Probability", y="MEDDPICC %", size="Revenue", color="Status",
        color_discrete_map=STATUS_COLORS, hover_name="Account",
        size_max=38,
    )
    fig.add_shape(type="rect", x0=50, x1=100, y0=0, y1=40,
                  fillcolor="#D64545", opacity=0.08, line_width=0)
    fig.add_annotation(x=75, y=42, text="Forecast-Risiko-Zone", showarrow=False,
                        font=dict(color="#A64E20", size=11))
    fig.update_layout(
        height=380, margin=dict(l=10, r=10, t=30, b=10),
        font=dict(family="Raleway, sans-serif", color="#1B1D26"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.35),
    )
    st.plotly_chart(fig, width='stretch')

    risky = df[df["Forecast-Risiko"]]
    if not risky.empty:
        st.markdown(
            '<div class="axon-alert axon-alert-warning">⚠️ '
            f'{len(risky)} Opportunity(s) mit hoher CRM-Probability, aber niedriger MEDDPICC-Qualifizierung '
            '– mögliches Forecast-Risiko.</div>',
            unsafe_allow_html=True,
        )


def pipeline_risk_chart(opportunities):
    matched = [o for o in opportunities if o["opty_id"] is not None]
    order = ["Unqualified", "At Risk", "Progressing / Validating", "High Probability", "Ohne Scorecard"]
    sums = {s: 0 for s in order}
    for o in matched:
        sums[o["meddpicc_status"]] += o["revenue"] or 0

    fig = go.Figure(go.Bar(
        x=order, y=[sums[s] for s in order],
        marker_color=[STATUS_COLORS[s] for s in order],
        text=[f"{sums[s]/1000:.0f} T€" for s in order],
        textposition="outside",
    ))
    fig.update_layout(
        height=320, margin=dict(l=10, r=10, t=20, b=10),
        font=dict(family="Raleway, sans-serif", color="#1B1D26"),
        yaxis_title="Revenue (€)", xaxis_title=None,
    )
    st.plotly_chart(fig, width='stretch')


def change_summary(opportunities):
    """Was hat sich seit dem letzten Stand veraendert -- im Click-Dummy simuliert."""
    entries = []
    for o in opportunities:
        if not o["opty_id"]:
            continue
        if o["history"] and len(o["history"]) >= 2:
            prev, curr = o["history"][-2], o["history"][-1]
            delta = curr["grade"] - prev["grade"]
            if delta != 0:
                entries.append(f"**{o['account_name']}** – MEDDPICC {prev['grade']} → {curr['grade']} ({delta:+d})")
        if o["is_forecast_risk"]:
            entries.append(f"**{o['account_name']}** – hohe Probability ({o['probability']}%) trotz {o['meddpicc_status']}")
    if not entries:
        st.caption("Keine wesentlichen Veränderungen im simulierten Zeitraum.")
        return
    for e in entries[:6]:
        st.markdown(f"- {e}")


def data_quality_widget(opportunities):
    matched = [o for o in opportunities if o["opty_id"] is not None]
    with_sc = [o for o in matched if o["has_scorecard"]]
    unmatched = [o for o in opportunities if o["opty_id"] is None]
    ambiguous = [o for o in unmatched if o["match_status"] == "unmatched_ambiguous"]
    none_found = [o for o in unmatched if o["match_status"] == "unmatched_no_candidate"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Opportunities mit Scorecard", f"{len(with_sc)} / {len(matched)}")
    c2.metric("Ohne Scorecard", len(matched) - len(with_sc))
    c3.metric("Kein Match gefunden", len(none_found))
    c4.metric("Mehrdeutig", len(ambiguous))


def stage_funnel_chart(opportunities, weighting_mode: str, threshold_pct: int):
    """weighting_mode: 'crm' oder 'meddpicc'."""
    from mock_data import STAGE_ORDER

    stage_values = {s: 0 for s in STAGE_ORDER}
    for o in opportunities:
        if not o["sales_stage"]:
            continue
        if weighting_mode == "crm":
            value = (o["revenue"] or 0) * (o["probability"] or 0) / 100
        else:  # meddpicc-gefiltert: voller Revenue nur wenn Schwelle erreicht
            if o["meddpicc_grade"] is None:
                continue
            pct = o["meddpicc_grade"] / MAX_GRADE * 100
            value = (o["revenue"] or 0) if pct >= threshold_pct else 0
        stage_values[o["sales_stage"]] += value

    stages_present = [s for s in STAGE_ORDER if stage_values[s] > 0] or STAGE_ORDER
    fig = go.Figure(go.Funnel(
        y=stages_present,
        x=[stage_values[s] for s in stages_present],
        textinfo="value+percent initial",
        marker=dict(color=["#1C5DB3", "#8D3CC6", "#F77039", "#00A587", "#6B6F7E", "#1B1D26"][:len(stages_present)]),
    ))
    fig.update_layout(
        height=380, margin=dict(l=10, r=10, t=20, b=10),
        font=dict(family="Raleway, sans-serif", color="#1B1D26"),
    )
    st.plotly_chart(fig, width="stretch")


def stage_cluster_view(opportunities, merged: bool, time_start, time_end, threshold_pct, on_select):
    """Gruppiert Opportunities nach Sales-Stage-Cluster, sortiert je Cluster nach Close Date,
    markiert kritische Opportunities (Close Date im Zeitraum + MEDDPICC unter Schwelle)."""
    from mock_data import STAGE_CLUSTER_MAP, CLUSTER_ORDER_MERGED, CLUSTER_ORDER_FULL, MAX_GRADE

    cluster_order = CLUSTER_ORDER_MERGED if merged else CLUSTER_ORDER_FULL
    grouped = {c: [] for c in cluster_order}
    for o in opportunities:
        if not o["sales_stage"]:
            continue
        cluster = STAGE_CLUSTER_MAP[o["sales_stage"]] if merged else o["sales_stage"]
        grouped.setdefault(cluster, []).append(o)

    for cluster in cluster_order:
        items = grouped.get(cluster, [])
        if not items:
            continue
        items = sorted(items, key=lambda o: o["close_date"])
        st.markdown(f"##### {cluster} · {len(items)} Opportunities")

        rows = []
        for o in items:
            is_critical = (
                o["close_date"] is not None and time_start <= o["close_date"] <= time_end
                and o["meddpicc_grade"] is not None
                and (o["meddpicc_grade"] / MAX_GRADE * 100) < threshold_pct
            )
            meddpicc_pct = f"{o['meddpicc_grade']/MAX_GRADE:.0%}" if o["meddpicc_grade"] is not None else "–"
            rows.append({
                "⚠": "🔴" if is_critical else "",
                "Account": o["account_name"],
                "Opportunity": o["opty_name"],
                "Close Date": o["close_date"],
                "Revenue": o["revenue"],
                "MEDDPICC %": meddpicc_pct,
                "Status": o["meddpicc_status"],
                "_opty_id": o["opty_id"],
            })
        df = pd.DataFrame(rows)
        st.dataframe(
            df.drop(columns=["_opty_id"]),
            hide_index=True, width="stretch",
            column_config={
                "Revenue": st.column_config.NumberColumn(format="%d €"),
                "Close Date": st.column_config.DateColumn(format="DD.MM.YYYY"),
            },
        )
        n_critical = sum(1 for r in rows if r["⚠"] == "🔴")
        if n_critical:
            st.markdown(
                f'<div class="axon-alert axon-alert-warning">🔴 {n_critical} Opportunity(s) in diesem Cluster '
                f'closen im gewählten Zeitraum, aber liegen unter dem MEDDPICC-Schwellenwert von {threshold_pct}%.</div>',
                unsafe_allow_html=True,
            )
        st.markdown("")
