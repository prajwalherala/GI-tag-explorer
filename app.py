from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="GI Tag Explorer",
    page_icon="🌿",
    layout="wide"
)

st.title("🌿 GI Tag Explorer")
st.caption("Discover and compare GI-tagged products from Kerala and Karnataka.")

# Load the CSV saved by your notebook.
file = Path(__file__).with_name("gi_products.csv")

if not file.exists():
    st.error("Save gi_products.csv in the same folder as app.py.")
    st.stop()

df = pd.read_csv(file, dtype=str).fillna("")

# Combine both spellings into one category.
df["type"] = df["type"].str.strip().replace({"Handicrafts": "Handicraft"})

# Filters
st.sidebar.header("Filters")

states = sorted(df["selected_state"].unique())
categories = sorted(df["type"].unique())

state = st.sidebar.selectbox("State", ["Both states", *states])
category = st.sidebar.selectbox("Category", ["All categories", *categories])
search = st.sidebar.text_input("Search product name", placeholder="Aranmula")

results = df.copy()

if state != "Both states":
    results = results[results["selected_state"] == state]

if category != "All categories":
    results = results[results["type"] == category]

if search.strip():
    results = results[
        results["product"].str.contains(search.strip(), case=False, regex=False)
    ]

if results.empty:
    st.info("No products match these filters. Try another category or search.")
    st.stop()

# Summary cards
col1, col2, col3 = st.columns(3)
col1.metric("Product listings", len(results))
col2.metric("Categories", results["type"].nunique())
col3.metric("States shown", results["selected_state"].nunique())

st.divider()

explore, compare = st.tabs(["Browse Products", "Compare Categories"])

with explore:
    table = results[["product", "type", "selected_state", "year"]].rename(
        columns={
            "product": "Product",
            "type": "Category",
            "selected_state": "State",
            "year": "Year"
        }
    )

    st.dataframe(table.sort_values("Product"), hide_index=True)

    st.download_button(
        "Download filtered results",
        data=table.to_csv(index=False).encode("utf-8-sig"),
        file_name="gi_products_filtered.csv",
        mime="text/csv"
    )

with compare:
    st.subheader("Product listings by category")

    counts = (
        results.groupby(["type", "selected_state"])
        .size()
        .unstack(fill_value=0)
    )

    st.bar_chart(counts, stack=False)
    st.caption("Select Both states in the sidebar to compare Kerala and Karnataka.")

st.caption(
    "Data source: [Geographical indications in India]"
    "(https://en.wikipedia.org/wiki/List_of_geographical_indications_in_India)"
)