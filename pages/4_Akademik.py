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
    percentage,
    read_default_csv,
    sidebar_brand,
)

apply_page_config("Akademik", "🎓")
sidebar_brand()
page_header(
    "Kinerja Akademik",
    "Monitoring mahasiswa aktif, status akademik, risiko DO, kelulusan, IPK, dan rasio dosen–mahasiswa.",
    "🎓",
)
demo_notice()

required = {
    "Tahun",
    "Program Studi",
    "Mahasiswa Aktif",
    "Cuti",
    "Nonaktif",
    "Risiko DO",
    "Lulusan",
    "Lulus Tepat Waktu (%)",
    "IPK Rata-rata",
}
df = dataset_from_sidebar(
    "Unggah data akademik",
    "data_akademik.csv",
    required,
    key="upload_akademik",
)

numeric_cols = [
    "Tahun",
    "Mahasiswa Aktif",
    "Cuti",
    "Nonaktif",
    "Risiko DO",
    "Lulusan",
    "Lulus Tepat Waktu (%)",
    "IPK Rata-rata",
]
for col in numeric_cols:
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

active = filtered["Mahasiswa Aktif"].sum()
leave = filtered["Cuti"].sum()
inactive = filtered["Nonaktif"].sum()
risk = filtered["Risiko DO"].sum()
graduates = filtered["Lulusan"].sum()
weighted_gpa = (
    (filtered["IPK Rata-rata"] * filtered["Mahasiswa Aktif"]).sum() / active
    if active else 0
)
weighted_ontime = (
    (filtered["Lulus Tepat Waktu (%)"] * filtered["Lulusan"]).sum() / graduates
    if graduates else 0
)

cols = st.columns(6)
cols[0].metric("Mahasiswa Aktif", number(active))
cols[1].metric("Cuti", number(leave))
cols[2].metric("Nonaktif", number(inactive))
cols[3].metric("Risiko DO", number(risk), f"{percentage(risk, active):.1f}% dari aktif")
cols[4].metric("Lulusan", number(graduates))
cols[5].metric("IPK Rata-rata", f"{weighted_gpa:.2f}")

tab1, tab2, tab3 = st.tabs(["Kinerja", "Risiko & Rasio", "Data & Ekspor"])

with tab1:
    left, right = st.columns(2)

    with left:
        student_long = filtered.melt(
            id_vars="Program Studi",
            value_vars=["Mahasiswa Aktif", "Cuti", "Nonaktif", "Risiko DO"],
            var_name="Status",
            value_name="Jumlah",
        )
        fig = px.bar(
            student_long,
            x="Program Studi",
            y="Jumlah",
            color="Status",
            barmode="group",
            text_auto=True,
            title="Status Mahasiswa per Program Studi",
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.bar(
            filtered,
            x="Program Studi",
            y="Lulus Tepat Waktu (%)",
            text_auto=".1f",
            range_y=[0, 100],
            title=f"Kelulusan Tepat Waktu — rata-rata {weighted_ontime:.1f}%",
        )
        st.plotly_chart(fig, use_container_width=True)

    fig = px.scatter(
        filtered,
        x="IPK Rata-rata",
        y="Lulus Tepat Waktu (%)",
        size="Mahasiswa Aktif",
        color="Program Studi",
        hover_name="Program Studi",
        title="Hubungan IPK dan Kelulusan Tepat Waktu",
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    sdm = read_default_csv("data_sdm.csv")
    permanent = (
        sdm[sdm["Status"] == "Dosen Tetap"]
        .groupby("Program Studi", as_index=False)
        .size()
        .rename(columns={"size": "Dosen Tetap"})
    )
    ratio = filtered.merge(permanent, on="Program Studi", how="left")
    ratio["Dosen Tetap"] = ratio["Dosen Tetap"].fillna(0)
    ratio["Rasio Mahasiswa per Dosen"] = (
        ratio["Mahasiswa Aktif"]
        .div(ratio["Dosen Tetap"].replace(0, pd.NA))
        .fillna(0)
        .round(1)
    )
    ratio["Persentase Risiko DO"] = (
        ratio["Risiko DO"]
        .div(ratio["Mahasiswa Aktif"].replace(0, pd.NA))
        .mul(100)
        .fillna(0)
        .round(1)
    )

    fig = px.bar(
        ratio,
        x="Program Studi",
        y="Rasio Mahasiswa per Dosen",
        text_auto=".1f",
        title="Rasio Mahasiswa terhadap Dosen Tetap",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        ratio[
            [
                "Program Studi",
                "Mahasiswa Aktif",
                "Dosen Tetap",
                "Rasio Mahasiswa per Dosen",
                "Risiko DO",
                "Persentase Risiko DO",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

with tab3:
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    download_csv(filtered, "data_akademik_terfilter.csv")
