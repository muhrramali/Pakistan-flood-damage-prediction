"""Interactive views of the four supplied CSV datasets and EDA charts."""

from pathlib import Path

import streamlit as st

from src.ui_helpers import (
    cached_district,
    cached_events,
    cached_national,
    cached_province,
    project_root,
)


st.title("Data Explorer")
tables = [
    ("District records", cached_district()),
    ("National records", cached_national()),
    ("Province records", cached_province()),
    ("Event timeline", cached_events()),
]

for title, original in tables:
    with st.expander(title, expanded=title == "District records"):
        filtered = original.copy()
        filters = st.columns(3)
        if "year" in filtered.columns:
            years = sorted(filtered["year"].dropna().unique().tolist())
            chosen_years = filters[0].multiselect(
                f"{title}: year", years, default=years, key=f"{title}_year"
            )
            filtered = filtered[filtered["year"].isin(chosen_years)]
        if "province" in filtered.columns:
            provinces = sorted(filtered["province"].dropna().unique().tolist())
            chosen_provinces = filters[1].multiselect(
                f"{title}: province",
                provinces,
                default=provinces,
                key=f"{title}_province",
            )
            filtered = filtered[filtered["province"].isin(chosen_provinces)]
        elif "primary_provinces_hit" in filtered.columns:
            provinces = sorted(
                {
                    province.strip()
                    for cell in filtered["primary_provinces_hit"].dropna()
                    for province in cell.split(";")
                }
            )
            chosen_provinces = filters[1].multiselect(
                f"{title}: province",
                provinces,
                default=provinces,
                key=f"{title}_province",
            )
            filtered = filtered[
                filtered["primary_provinces_hit"].apply(
                    lambda cell: any(
                        province.strip() in chosen_provinces
                        for province in str(cell).split(";")
                    )
                )
            ]
        flood_type_column = (
            "flood_type"
            if "flood_type" in filtered.columns
            else "primary_cause"
            if "primary_cause" in filtered.columns
            else None
        )
        if flood_type_column:
            flood_types = sorted(
                filtered[flood_type_column].dropna().unique().tolist()
            )
            chosen_types = filters[2].multiselect(
                f"{title}: flood type",
                flood_types,
                default=flood_types,
                key=f"{title}_flood_type",
            )
            filtered = filtered[filtered[flood_type_column].isin(chosen_types)]
        st.dataframe(filtered, width="stretch", hide_index=True)

st.subheader("Exploratory analysis")
captions = [
    ("fig1_national_trend.png", "National deaths and economic-loss trends."),
    ("fig2_province_mortality.png", "Reported mortality by province."),
    ("fig3_districts.png", "District-level impact patterns in the available records."),
    (
        "fig4_aid_gap.png",
        "UN appeal versus received aid; the 2025 timeline records 70% received.",
    ),
]
columns = st.columns(2)
figure_dir = project_root() / "eda_figures"
for index, (filename, caption) in enumerate(captions):
    with columns[index % 2]:
        image_path = figure_dir / filename
        if image_path.exists():
            st.image(str(image_path), caption=caption, width="stretch")
        else:
            st.warning(f"Figure not found: {image_path.name}")
