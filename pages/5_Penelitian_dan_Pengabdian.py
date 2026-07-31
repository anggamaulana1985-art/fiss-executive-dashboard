from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    apply_page_config,
    dataset_from_sidebar,
    demo_notice,
    download_csv,
    number,
    page_header,
    rupiah,
    sidebar_brand,
)

apply_page_config("Penelitian dan Pengabdian", "🔬")
sidebar_brand()
page_header(
    "Penelitian, Pengabdian, dan Luaran",
    "Monitoring produktivitas tridarma, publikasi, HKI, buku, kolaborasi mahasiswa, dan pendanaan.",
    "🔬",
)
demo_notice()

required = {
    "Tahun",
    "Program Studi",
    "Penelitian",
    "Pengabdian",
    "Publikasi Sinta",
    "Publikasi Scopus",
    "HKI",
    "Buku",
    "Kolaborasi Mahasiswa",
    "Dana Penelitian",
    "Dana Pengabdian",
}
df = dataset_from_sidebar(
    "Unggah data tridarma",
    "data_tridarma.csv",
    required,
    key="upload_tridarma",
)

for col in required - {"Program Studi"}:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
df["Tahun"] = df["Tahun"].astype(int)

with st.sidebar:
    st.markdown("---")
    years = sorted(df["Tahun"].unique(), reverse=True)
    programs = sorted(df["Program Studi"].unique())
    selected_year = st.selectbox("Tahun", years)
    selected_programs = st.multiselect("Program Studi", programs, default=programs)

filtered = df[
    (df["Tahun"] == selected_year)
    & df["Program Studi"].isin(selected_programs)
].copy()

if filtered.empty:
    st.warning("Tidak ada data sesuai filter.")
    st.stop()

research = filtered["Penelitian"].sum()
service = filtered["Pengabdian"].sum()
publications = filtered["Publikasi Sinta"].sum() + filtered["Publikasi Scopus"].sum()
hki = filtered["HKI"].sum()
books = filtered["Buku"].sum()
student_collab = filtered["Kolaborasi Mahasiswa"].sum()
funding = filtered["Dana Penelitian"].sum() + filtered["Dana Pengabdian"].sum()

cols = st.columns(7)
cols[0].metric("Penelitian", number(research))
cols[1].metric("Pengabdian", number(service))
cols[2].metric("Publikasi", number(publications))
cols[3].metric("HKI", number(hki))
cols[4].metric("Buku", number(books))
cols[5].metric("Kolaborasi Mahasiswa", number(student_collab))
cols[6].metric("Total Pendanaan", rupiah(funding))

tab1, tab2 = st.tabs(["Analisis Luaran", "Data & Ekspor"])

with tab1:
    output_cols = [
        "Penelitian",
        "Pengabdian",
        "Publikasi Sinta",
        "Publikasi Scopus",
        "HKI",
        "Buku",
    ]
    output_long = filtered.melt(
        id_vars="Program Studi",
        value_vars=output_cols,
        var_name="Luaran",
        value_name="Jumlah",
    )

    fig = px.bar(
        output_long,
        x="Program Studi",
        y="Jumlah",
        color="Luaran",
        barmode="group",
        text_auto=True,
        title="Luaran Tridarma per Program Studi",
    )
    st.plotly_chart(fig, use_container_width=True)

    funding_df = filtered.melt(
        id_vars="Program Studi",
        value_vars=["Dana Penelitian", "Dana Pengabdian"],
        var_name="Jenis Dana",
        value_name="Nilai",
    )
    fig = px.bar(
        funding_df,
        x="Program Studi",
        y="Nilai",
        color="Jenis Dana",
        barmode="stack",
        text_auto=".2s",
        title="Pendanaan Penelitian dan Pengabdian",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(filtered, use_container_width=True, hide_index=True)

with tab2:
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    download_csv(filtered, "data_tridarma_terfilter.csv")
