"""Bitscale guided first run: clickable mock-up for the product challenge.

All data is fictional (.example domains, fake numbers). Enrichment results are simulated.
"""
import copy

import pandas as pd
import streamlit as st

import logic as L

st.set_page_config(page_title="Bitscale · Guided first run (mock-up)", page_icon="🧭", layout="wide")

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


# ---------- sidebar ----------
with st.sidebar:
    st.markdown("### Trial credits")
    st.progress(max(S.credits, 0) / L.TRIAL_CREDITS, text=f"{S.credits:.0f} of {L.TRIAL_CREDITS} left")
    st.caption(f"Cost rule (from the data): rows × columns × {L.CREDITS_PER_CELL} credits.")
    st.divider()
    st.markdown("**Steps**")
    for i, name in enumerate(["About you", "Start a grid", "First enrichment", "Result and scale up"], 1):
        st.markdown(("👉 " if S.step == i else "✓ " if S.step > i else "○ ") + name)
    st.divider()
    st.button("Start over", on_click=reset, use_container_width=True)
    st.caption("Mock-up for the Bitscale × Stepsmart challenge. Fictional data; results are simulated.")

st.title("Guided first run")
st.caption("One recommended enrichment · 10 rows pre-selected · credits shown before the click")

# ---------- step 1: about you ----------
if S.step == 1:
    st.subheader("Welcome! Two quick questions")
    c1, c2 = st.columns(2)
    with c1:
        S.persona = st.radio("What best describes you?",
                             ["SDR / AE", "Outbound agency", "RevOps / GTM engineer"], index=0)
    with c2:
        S.need = st.radio("What do you need for your list first?", ["Emails", "Phones", "Company info"], index=0,
                          help="This one question keeps the recommendation matched to your goal.")
    st.button("Continue →", type="primary", on_click=go, args=(2,))

# ---------- step 2: start a grid ----------
elif S.step == 2:
    st.subheader("Start a grid")
    src = st.radio("Where do your rows come from?", list(L.SOURCES.keys()), index=0, horizontal=True)
    up = None
    if src == "CRM import (HubSpot / Salesforce)":
        st.warning("CRM import needs approval from your CRM admin, and many trial users get stuck here "
                   "with an empty grid. While you wait, you can export a CSV from your CRM and start now.")
        if st.button("Use a CSV instead", type="primary"):
            S.source, S.df = "CSV upload (messy headers)", L.load_source("CSV upload (messy headers)")
            go(3)
            st.rerun()
    else:
        if src.startswith("CSV"):
            up = st.file_uploader("Upload your own CSV (optional). Otherwise we use a sample with messy headers.",
                                  type="csv")
        df = pd.read_csv(up).fillna("") if up is not None else L.load_source(src)
        st.dataframe(df.head(8), use_container_width=True, hide_index=True)
        st.caption(f"{len(df)} rows ready.")
        if st.button("Load rows into grid →", type="primary"):
            S.source, S.df = src, df
            go(3)
            st.rerun()

# ---------- step 3: guided panel ----------
elif S.step == 3:
    df = S.df
    cols = L.detect_columns(df)
    rec = L.recommend(S.persona, S.need, cols)
    left, right = st.columns([3, 2], gap="large")

    with left:
        st.subheader(f"Your grid · {len(df)} rows")
        st.dataframe(df.head(15), use_container_width=True, hide_index=True)
        with st.expander("Browse all 115 enrichment tools (today's experience)"):
            st.caption("This is what new users face today. Users who open more tools run less, and later.")
            st.dataframe(pd.DataFrame({"tool": L.all_tools()}), height=240, hide_index=True,
                         use_container_width=True)

    with right:
        with st.container(border=True):
            st.markdown("<span style='color:#2F5BEA;font-weight:700;font-size:13px'>YOUR FIRST ENRICHMENT</span>",
                        unsafe_allow_html=True)
            st.caption(f"Recommended for {S.persona} · goal: {S.need}")
            options = [rec["pick"]] + rec["alternatives"]
            choice = st.radio("Recipe", options, index=0, label_visibility="collapsed",
                              format_func=lambda k: ("⭐ " if k == rec["pick"] else "") + L.RECIPES[k]["label"])
            st.caption("Why this pick: " + rec["reason"])
            if rec["warning"]:
                st.warning(rec["warning"])

            remaining = [i for i in range(len(df)) if i not in S.done_idx]
            rows = st.number_input("Rows to test", 1, max(1, len(remaining)), min(L.DEFAULT_ROWS, len(remaining)))
            cost = L.credit_cost(rows, choice)
            lo, hi = L.expected_range(choice, rec["kind"])
            m1, m2, m3 = st.columns(3)
            m1.metric("Credits", f"{cost:g}")
            m2.metric("Left after", f"{S.credits - cost:.0f}")
            m3.metric("Usually found", f"{lo}–{hi}%")
            st.caption(f"{rows} rows × {L.RECIPES[choice]['columns']} column(s) × {L.CREDITS_PER_CELL} = {cost:g} "
                       f"credits. Calculated by code, not AI.")
            ok = cost <= S.credits
            if not ok:
                st.error("Not enough credits for this run. Try fewer rows.")
            if st.button(f"Run on {rows} rows", type="primary", disabled=not ok, use_container_width=True):
                idx = remaining[:rows]
                res = L.simulate_run(df, idx, choice, cols, rec["kind"])
                S.credits -= cost
                S.done_idx += idx
                S.runs.append({"recipe": choice, "rows": rows, "cost": cost, "res": res, "kind": rec["kind"]})
                go(4)
                st.rerun()

# ---------- step 4: result and scale up ----------
elif S.step == 4:
    df, run = S.df, S.runs[-1]
    res = run["res"]
    found = (res["status"] == "Found").mean()
    usable = found >= 0.5
    st.subheader(f"Result: {L.RECIPES[run['recipe']]['label']} on {run['rows']} rows")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Found", f"{found:.0%}")
    c2.metric("Usable result", "Yes ✅" if usable else "Not yet")
    c3.metric("Credits used", f"{run['cost']:g}")
    c4.metric("Credits left", f"{S.credits:.0f}")

    view = df.loc[[r - 1 for r in res["row"]]].reset_index(drop=True)
    view.insert(0, "row", res["row"].values)
    view[L.RECIPES[run["recipe"]]["label"]] = res["result"].values
    view["status"] = res["status"].values
    st.dataframe(view, use_container_width=True, hide_index=True)
    lo, hi = L.expected_range(run["recipe"], run["kind"])
    st.info(f"Empty rows are normal: for this kind of list, {lo}–{hi}% is a typical found rate. "
            "Each empty row says why. Values are fictional and for the demo only.")

    remaining = [i for i in range(len(df)) if i not in S.done_idx]
    if remaining:
        with st.container(border=True):
            st.markdown("**Scale up**")
            full_cost = L.credit_cost(len(remaining), run["recipe"])
            per_row = L.credit_cost(1, run["recipe"])
            afford = int(S.credits // per_row) if per_row else 0
            n = min(len(remaining), afford)
            if n == 0:
                st.warning("You've used your trial credits. Upgrade to run the rest of the list.")
            else:
                if n < len(remaining):
                    st.caption(f"The full list ({len(remaining)} rows) needs {full_cost:g} credits; you have "
                               f"{S.credits:.0f}. You can run {n} more rows now.")
                else:
                    st.caption(f"Run the remaining {n} rows for {L.credit_cost(n, run['recipe']):g} credits.")
                b1, b2 = st.columns(2)
                if b1.button(f"Run on {n} more rows ({L.credit_cost(n, run['recipe']):g} credits)", type="primary"):
                    idx = remaining[:n]
                    cols = L.detect_columns(df)
                    res2 = L.simulate_run(df, idx, run["recipe"], cols, run["kind"])
                    cost2 = L.credit_cost(n, run["recipe"])
                    S.credits -= cost2
                    S.done_idx += idx
                    S.runs.append({"recipe": run["recipe"], "rows": n, "cost": cost2, "res": res2,
                                   "kind": run["kind"]})
                    st.rerun()
                if b2.button("Try a different recipe on new rows"):
                    go(3)
                    st.rerun()
    else:
        st.success("Every row in this grid has been enriched.")
