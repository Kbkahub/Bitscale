# Guided first run: concept mock-up for Bitscale

A clickable mock-up of the recommendation in my Bitscale × Stepsmart product challenge deck:
**a guided, credit-visible first run for every new trial user.**

When rows land in a new grid, the user sees one recommended enrichment (plus 2 alternatives),
10 rows are pre-selected, and the credit cost and expected found rate are shown before the click.

> Layout is inspired by a grid-based GTM tool; this is a concept, not the real product.
> All data in this repo is fictional (`.example` domains, `+91-000-…` numbers). Enrichment results are simulated.
> Nothing here describes real Bitscale performance.

## The flow
1. **About you**: persona + one question ("what do you need first?": emails, phones or company info).
2. **Start a grid**: people search, Google Maps, CSV (messy headers, or upload your own) or CRM import.
   CRM import shows the admin-approval problem and offers a CSV fallback.
3. **First enrichment panel**: one pick + 2 alternatives, chosen by rules (persona + need + columns found).
   Credits = rows × columns × 1.2, calculated in code. Google Maps lists get a "not found" warning.
   "Browse all 115 tools" shows today's experience for contrast.
4. **Result and scale up**: found rate, usable or not (≥50%), a reason for every empty row,
   credits left, and a "scale up" step that never spends more than the credits you have.

## Files
| File | What it is |
|---|---|
| `app.py` | Streamlit app (the screens) |
| `logic.py` | Column detection, recommendation rules, credit maths, simulated runs |
| `data/recipes.json` | The curated recipe list (label, columns, inputs needed, typical found rate) |
| `data/sample_*.csv` | Fictional sample lists for each start method |
| `data/all_tools.csv` | 115 placeholder tool names for the "today" contrast |
| `.streamlit/config.toml` | Light theme (optional; the app runs without it) |

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy free on Streamlit Community Cloud
1. Push this folder to a **public** GitHub repo.
2. Go to https://share.streamlit.io, sign in with GitHub, click **Create app**.
3. Pick the repo, branch `main`, main file `app.py`, then **Deploy**.
4. Share the app URL as the prototype link.
