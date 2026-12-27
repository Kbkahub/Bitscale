"""Guided first run: concept mock-up for the Bitscale × Stepsmart product challenge.

Layout is inspired by a grid-based GTM tool (sidebar, credit pill, grid, Enrichment button).
All data is fictional (.example domains, fake numbers). Enrichment results are simulated.
"""
import copy
import html

import pandas as pd
import streamlit as st

import logic as L

st.set_page_config(page_title="Guided first run · concept", page_icon="🧭", layout="wide",
                   initial_sidebar_state="expanded")

# ---------- styles ----------
st.markdown("""
<style>
header[data-testid="stHeader"] {display:none;}
#MainMenu, footer {visibility:hidden;}
.block-container {padding-top:1.2rem; padding-bottom:2rem; max-width:100%;}
[data-testid="stSidebar"] {background:#FAFAFA; border-right:1px solid #ECECEE;}
[data-testid="stSidebar"] .block-container {padding-top:1rem;}
.bs-brand {font-size:20px; font-weight:700; letter-spacing:-0.3px; color:#111827; margin:4px 0 2px;}
.bs-tag {font-size:11px; color:#6B7280; margin-bottom:14px;}
.bs-ws {display:flex; align-items:center; gap:8px; border:1px solid #E5E7EB; border-radius:8px;
        padding:6px 10px; background:#fff; font-size:13px; margin-bottom:14px;}
.bs-ws .av {width:22px; height:22px; border-radius:50%; background:#E0E7FF; color:#3730A3;
            display:flex; align-items:center; justify-content:center; font-size:12px; font-weight:700;}
.bs-sec {font-size:11px; color:#9CA3AF; margin:10px 0 4px;}
.bs-nav {display:flex; align-items:center; gap:8px; padding:7px 10px; border-radius:8px; font-size:14px;
         color:#374151; margin-bottom:2px;}
.bs-nav.on {background:#EEF2FF; color:#3730A3; font-weight:600;}
.bs-top {display:flex; justify-content:space-between; align-items:center; padding:4px 0 10px;
         border-bottom:1px solid #EFEFF1; margin-bottom:10px;}
.bs-title {font-size:17px; font-weight:600; color:#111827;}
.bs-saved {font-size:12px; color:#6B7280; margin-left:10px;}
.bs-pill {display:inline-flex; align-items:center; gap:6px; background:#ECFDF3; color:#067647;
          border:1px solid #D1FADF; border-radius:999px; padding:4px 10px; font-size:12px; font-weight:600;}
.bs-plan {background:#16A34A; color:#fff; border-radius:6px; padding:2px 8px; font-size:11px; font-weight:700;
          margin-left:6px;}
.bs-bar {display:flex; gap:18px; align-items:center; font-size:13px; color:#374151; margin:2px 0 10px;}
.bs-bar b {font-weight:600;}
.bs-chip {border:1px solid #E5E7EB; border-radius:6px; padding:3px 8px; background:#fff;}
table.bs-grid {border-collapse:collapse; width:100%; font-size:13px;}
table.bs-grid th {background:#F7F7F8; color:#374151; font-weight:600; text-align:left; padding:8px 10px;
                  border-bottom:1px solid #E5E7EB; border-right:1px solid #EFEFF1; white-space:nowrap;}
table.bs-grid td {padding:7px 10px; border-bottom:1px solid #F0F0F2; border-right:1px solid #F5F5F6;
                  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:220px; color:#1F2937;}
table.bs-grid td.n {color:#9CA3AF; width:28px; text-align:right;}
table.bs-grid td.p {color:#6366F1; width:20px;}
.src {display:inline-block; background:#F3F4F6; border-radius:999px; padding:2px 10px; font-size:12px;}
.fx {color:#6366F1; font-style:italic; margin-right:4px;}
.new {background:#EEF2FF !important;}
.ok {color:#067647; background:#ECFDF3; border-radius:6px; padding:2px 8px; font-size:12px;}
.nf {color:#9A3412; background:#FFF7ED; border-radius:6px; padding:2px 8px; font-size:12px;}
.bs-drawer-h {font-size:12px; font-weight:700; color:#4F46E5; letter-spacing:.4px;}
.bs-note {font-size:11px; color:#6B7280;}
.bs-hero {font-size:24px; font-weight:700; color:#111827; margin:6px 0 2px;}
.bs-sub {font-size:13px; color:#6B7280; margin-bottom:16px;}
.bs-concept {font-size:11px; color:#92400E; background:#FEF3C7; border-radius:6px; padding:3px 8px;
             display:inline-block;}
div[data-testid="stMetricValue"] {font-size:22px;}
</style>
""", unsafe_allow_html=True)

# ---------- state ----------
DEFAULTS = {"step": 1, "persona": "SDR / AE", "need": "Emails", "source": None, "df": None,
            "credits": float(L.TRIAL_CREDITS), "runs": [], "done_idx": []}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = copy.deepcopy(v)
S = st.session_state


def go(step):
    S.step = step


def reset():
    for k, v in DEFAULTS.items():
        S[k] = copy.deepcopy(v)


def esc(x):
    return html.escape(str(x))


# ---------- sidebar ----------
with st.sidebar:
    st.markdown("<div class='bs-brand'>Guided first run</div>"
                "<div class='bs-tag'>Concept mock-up · not the real app</div>"
                "<div class='bs-ws'><span class='av'>T</span>Trial Workspace</div>"
                "<div class='bs-sec'>Home</div>"
                f"<div class='bs-nav {'on' if S.step <= 2 else ''}'>▦ Home</div>"
                f"<div class='bs-nav {'on' if S.step >= 3 else ''}'>▤ My grid</div>"
                "<div class='bs-nav'>☰ Playbooks</div>"
                "<div class='bs-nav'>⚭ Integrations</div>"
                "<div class='bs-sec'>Other</div>"
                "<div class='bs-nav'>▢ Documentation</div>"
                "<div class='bs-nav'>⚙ Settings</div>", unsafe_allow_html=True)
    st.divider()
    st.markdown("**Trial credits**")
    st.progress(max(S.credits, 0) / L.TRIAL_CREDITS, text=f"{S.credits:.0f} of {L.TRIAL_CREDITS} left")
    st.caption(f"Cost rule: rows × columns × {L.CREDITS_PER_CELL} credits.")
    st.button("↺ Start over", on_click=reset, use_container_width=True)


def top_bar(title, saved=True):
    pill = (f"<span class='bs-pill'>🪙 {S.credits:.0f} / {L.TRIAL_CREDITS} credits</span>"
            f"<span class='bs-plan'>Trial</span>")
    st.markdown(f"<div class='bs-top'><div><span class='bs-title'>{esc(title)}</span>"
                f"{'<span class=bs-saved>☁ Changes saved</span>' if saved else ''}</div>"
                f"<div>{pill}</div></div>", unsafe_allow_html=True)


def grid_html(df, idx, extra=None, extra_name=None, kind="people"):
    """Render rows as a grid like the real product: row number, play icon, source pill, ƒ columns."""
    cols = list(df.columns)[:5]
    icon = "📍" if kind == "local_business" else "👤"
    head = "<tr><th></th><th></th><th>Source</th>" + "".join(f"<th><span class='fx'>ƒ</span>{esc(c)}</th>"
                                                            for c in cols)
    if extra is not None:
        head += f"<th class='new'>✦ {esc(extra_name)}</th><th class='new'>Status</th>"
    head += "</tr>"
    body = ""
    for j, i in enumerate(idx):
        row = df.loc[i]
        label = row[cols[0]] if len(cols) else ""
        if len(cols) > 1 and kind == "people" and "first" in cols[0].lower():
            label = f"{row[cols[0]]} {row[cols[1]]}"
        tds = "".join(f"<td>{esc(row[c])}</td>" for c in cols)
        if extra is not None:
            r = extra.iloc[j]
            tag = ("<span class='ok'>Found</span>" if r["status"] == "Found"
                   else f"<span class='nf'>{esc(r['status'].replace('Not found: ', 'Not found · '))}</span>")
            tds += f"<td class='new'>{esc(r['result'])}</td><td class='new'>{tag}</td>"
        body += (f"<tr><td class='n'>{i + 1}</td><td class='p'>▶</td>"
                 f"<td><span class='src'>{icon} {esc(label)}</span></td>{tds}</tr>")
    return f"<div style='overflow-x:auto'><table class='bs-grid'>{head}{body}</table></div>"


# ---------- step 1: onboarding ----------
if S.step == 1:
    top_bar("Home", saved=False)
    st.markdown("<div class='bs-hero'>Welcome! Let's get your first useful result.</div>"
                "<div class='bs-sub'>Two quick questions so we can suggest the right first step.</div>",
                unsafe_allow_html=True)
    with st.container(border=True):
        c1, c2 = st.columns(2)
        with c1:
            S.persona = st.radio("What best describes you?",
                                 ["SDR / AE", "Outbound agency", "RevOps / GTM engineer"], index=0)
        with c2:
            S.need = st.radio("What do you need for your list first?", ["Emails", "Phones", "Company info"],
                              index=0, help="This one question keeps the recommendation matched to your goal.")
        st.button("Continue →", type="primary", on_click=go, args=(2,))
    st.markdown("<span class='bs-concept'>Concept mock-up for the Bitscale × Stepsmart challenge · "
                "fictional data · simulated results</span>", unsafe_allow_html=True)

# ---------- step 2: home / start a grid ----------
elif S.step == 2:
    top_bar("Home", saved=False)
    st.markdown("<div class='bs-hero'>Start your first grid</div>"
                "<div class='bs-sub'>Pick where your rows come from.</div>", unsafe_allow_html=True)
    cards = [("People / company search", "👤 Find People", "Search contacts by title and company"),
             ("Google Maps", "📍 Google Maps", "Local businesses in a city"),
             ("CSV upload (messy headers)", "📄 Import CSV", "Upload your own list"),
             ("CRM import (HubSpot / Salesforce)", "⇄ CRM import", "HubSpot / Salesforce")]
    cs = st.columns(4)
    for c, (key, title, sub) in zip(cs, cards):
        with c:
            with st.container(border=True):
                st.markdown(f"**{title}**")
                st.caption(sub)
                if st.button("Select", key=f"src_{key}", use_container_width=True,
                             type="primary" if S.source == key else "secondary"):
                    S.source = key
                    st.rerun()
    src = S.source
    if src == "CRM import (HubSpot / Salesforce)":
        st.warning("CRM import needs approval from your CRM admin, and many trial users get stuck here with an "
                   "empty grid. While you wait, export a CSV from your CRM and start now.")
        if st.button("Use a CSV instead", type="primary"):
            S.source, S.df = "CSV upload (messy headers)", L.load_source("CSV upload (messy headers)")
            go(3)
            st.rerun()
    elif src:
        up = None
        if src.startswith("CSV"):
            up = st.file_uploader("Upload your own CSV (optional). Otherwise we use a sample with messy headers.",
                                  type="csv")
        df = pd.read_csv(up).fillna("") if up is not None else L.load_source(src)
        kind = L.list_kind(L.detect_columns(df))
        st.markdown(grid_html(df, list(range(min(6, len(df)))), kind=kind), unsafe_allow_html=True)
        st.caption(f"{len(df)} rows ready.")
        if st.button("+ Create grid with these rows", type="primary"):
            S.df = df
            go(3)
            st.rerun()

# ---------- step 3: grid + guided drawer ----------
elif S.step == 3:
    df = S.df
    cols = L.detect_columns(df)
    rec = L.recommend(S.persona, S.need, cols)
    top_bar(f"{'Company' if rec['kind'] == 'local_business' else 'People'} · My first grid")
    st.markdown(f"<div class='bs-bar'><span class='bs-chip'>Data Sources ▾</span>"
                f"<span>▤ <b>{len(df)}/{len(df)}</b> Rows</span>"
                f"<span>▥ <b>{min(5, len(df.columns))}/{len(df.columns)}</b> Columns</span>"
                f"<span>⏷ No filters</span></div>", unsafe_allow_html=True)
    left, right = st.columns([3, 1.45], gap="medium")

    with left:
        remaining = [i for i in range(len(df)) if i not in S.done_idx]
        st.markdown(grid_html(df, list(range(min(15, len(df)))), kind=rec["kind"]), unsafe_allow_html=True)
        with st.expander("✦ Enrichment ▾  ·  browse all 115 tools (today's experience)"):
            st.caption("This is what new users face today. Users who open more tools run less, and later.")
            st.dataframe(pd.DataFrame({"tool": L.all_tools()}), height=240, hide_index=True,
                         use_container_width=True)

    with right:
        with st.container(border=True):
            st.markdown("<div class='bs-drawer-h'>✦ YOUR FIRST ENRICHMENT</div>", unsafe_allow_html=True)
            st.caption(f"Recommended for {S.persona} · goal: {S.need}")
            options = [rec["pick"]] + rec["alternatives"]
            choice = st.radio("Recipe", options, index=0, label_visibility="collapsed",
                              format_func=lambda k: ("⭐ " if k == rec["pick"] else "") + L.RECIPES[k]["label"])
            st.caption("Why this pick: " + rec["reason"])
            if rec["warning"]:
                st.warning(rec["warning"])
            rows = st.number_input("Rows to test", 1, max(1, len(remaining)),
                                   min(L.DEFAULT_ROWS, len(remaining)))
            cost = L.credit_cost(rows, choice)
            lo, hi = L.expected_range(choice, rec["kind"])
            m1, m2, m3 = st.columns(3)
            m1.metric("Credits", f"{cost:g}")
            m2.metric("Left after", f"{S.credits - cost:.0f}")
            m3.metric("Usually found", f"{lo}–{hi}%")
            st.markdown(f"<div class='bs-note'>{rows} rows × {L.RECIPES[choice]['columns']} column(s) × "
                        f"{L.CREDITS_PER_CELL} = {cost:g} credits · calculated by code, not AI</div>",
                        unsafe_allow_html=True)
            ok = cost <= S.credits
            if not ok:
                st.error("Not enough credits for this run. Try fewer rows.")
            if st.button(f"▶ Run on {rows} rows", type="primary", disabled=not ok, use_container_width=True):
                idx = remaining[:rows]
                res = L.simulate_run(df, idx, choice, cols, rec["kind"])
                S.credits -= cost
                S.done_idx += idx
                S.runs.append({"recipe": choice, "rows": rows, "cost": cost, "res": res, "kind": rec["kind"]})
                go(4)
                st.rerun()
            st.markdown("<div class='bs-note'>Scale up after you see a good result.</div>",
                        unsafe_allow_html=True)

# ---------- step 4: result + scale up ----------
elif S.step == 4:
    df, run = S.df, S.runs[-1]
    res = run["res"]
    label = L.RECIPES[run["recipe"]]["label"]
    found = (res["status"] == "Found").mean()
    usable = found >= 0.5
    top_bar(f"{'Company' if run['kind'] == 'local_business' else 'People'} · My first grid")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Found", f"{found:.0%}")
    c2.metric("Usable result", "Yes ✅" if usable else "Not yet")
    c3.metric("Credits used", f"{run['cost']:g}")
    c4.metric("Credits left", f"{S.credits:.0f}")

    idx = [r - 1 for r in res["row"]]
    st.markdown(grid_html(df, idx, extra=res, extra_name=label, kind=run["kind"]), unsafe_allow_html=True)
    lo, hi = L.expected_range(run["recipe"], run["kind"])
    st.info(f"Empty rows are normal: for this kind of list, {lo}–{hi}% is a typical found rate. "
            "Each empty row says why. Values are fictional, for the demo only.")

    remaining = [i for i in range(len(df)) if i not in S.done_idx]
    if remaining:
        with st.container(border=True):
            st.markdown("**Scale up**")
            per_row = L.credit_cost(1, run["recipe"])
            afford = int(S.credits // per_row) if per_row else 0
            n = min(len(remaining), afford)
            if n == 0:
                st.warning("You've used your trial credits. Upgrade to run the rest of the list.")
            else:
                full_cost = L.credit_cost(len(remaining), run["recipe"])
                if n < len(remaining):
                    st.caption(f"The full list ({len(remaining)} rows) needs {full_cost:g} credits; you have "
                               f"{S.credits:.0f}. You can run {n} more rows now.")
                else:
                    st.caption(f"Run the remaining {n} rows for {L.credit_cost(n, run['recipe']):g} credits.")
                b1, b2 = st.columns(2)
                if b1.button(f"▶ Run on {n} more rows ({L.credit_cost(n, run['recipe']):g} credits)",
                             type="primary"):
                    new_idx = remaining[:n]
                    res2 = L.simulate_run(df, new_idx, run["recipe"], L.detect_columns(df), run["kind"])
                    cost2 = L.credit_cost(n, run["recipe"])
                    S.credits -= cost2
                    S.done_idx += new_idx
                    S.runs.append({"recipe": run["recipe"], "rows": n, "cost": cost2, "res": res2,
                                   "kind": run["kind"]})
                    st.rerun()
                if b2.button("Try a different recipe on new rows"):
                    go(3)
                    st.rerun()
    else:
        st.success("Every row in this grid has been enriched.")
