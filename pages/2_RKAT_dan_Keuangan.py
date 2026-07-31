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
    rupiah,
    sidebar_brand,
)

apply_page_config("RKAT dan Keuangan", "💰")
sidebar_brand()
page_header(
    "RKAT dan Keuangan",
    "Pengendalian pagu, realisasi, serapan, pelaksanaan program, dan risiko keterlambatan.",
    "💰",
)
demo_notice()

required = {
    "Tahun",
    "Unit",
    "Program",
    "IKU",
    "Pagu",
    "Realisasi",
    "Status Kegiatan",
    "Batas Waktu",
}
df = dataset_from_sidebar(
    "Unggah data RKAT",
    "data_rkat.csv",
    required,
    key="upload_rkat",
    parse_dates=["Batas Waktu"],
)

for col in ["Tahun", "Pagu", "Realisasi"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
df["Tahun"] = df["Tahun"].astype(int)
df["Batas Waktu"] = pd.to_datetime(df["Batas Waktu"], errors="coerce")

with st.sidebar:
    st.markdown("---")
    years = sorted(df["Tahun"].unique(), reverse=True)
    units = sorted(df["Unit"].unique())
    selected_year = st.selectbox("Tahun", years)
    selected_units = st.multiselect("Unit", units, default=units)

filtered = df[
    (df["Tahun"] == selected_year) & df["Unit"].isin(selected_units)
].copy()

if filtered.empty:
    st.warning("Tidak ada data sesuai filter.")
    st.stop()

pagu = filtered["Pagu"].sum()
realisasi = filtered["Realisasi"].sum()
sisa = pagu - realisasi
serapan = percentage(realisasi, pagu)
belum_selesai = int((filtered["Status Kegiatan"] != "Selesai").sum())
terlambat = int(
    (
        (filtered["Batas Waktu"] < pd.Timestamp.today().normalize())
        & (filtered["Status Kegiatan"] != "Selesai")
    ).sum()
)

cols = st.columns(6)
cols[0].metric("Total Pagu", rupiah(pagu))
cols[1].metric("Realisasi", rupiah(realisasi))
cols[2].metric("Sisa Anggaran", rupiah(sisa))
cols[3].metric("Serapan", f"{serapan:.1f}%")
cols[4].metric("Belum Selesai", number(belum_selesai))
cols[5].metric("Terlambat", number(terlambat))

st.progress(min(serapan / 100, 1.0), text=f"Serapan anggaran {serapan:.1f}%")

tab1, tab2, tab3 = st.tabs(["Analisis", "Peringatan", "Data & Ekspor"])

with tab1:
    unit_summary = filtered.groupby("Unit", as_index=False).agg(
        Pagu=("Pagu", "sum"),
        Realisasi=("Realisasi", "sum"),
    )
    unit_summary["Serapan (%)"] = (
        unit_summary["Realisasi"]
        .div(unit_summary["Pagu"].replace(0, pd.NA))
        .mul(100)
        .fillna(0)
        .round(1)
    )

    left, right = st.columns(2)
    with left:
        unit_long = unit_summary.melt(
            id_vars="Unit",
            value_vars=["Pagu", "Realisasi"],
            var_name="Indikator",
            value_name="Nilai",
        )
        fig = px.bar(
            unit_long,
            x="Unit",
            y="Nilai",
            color="Indikator",
            barmode="group",
            text_auto=".2s",
            title="Pagu dan Realisasi per Unit",
        )
        fig.update_layout(legend_title_text="")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        iku_summary = filtered.groupby("IKU", as_index=False)["Pagu"].sum()
        fig = px.pie(
            iku_summary,
            names="IKU",
            values="Pagu",
            hole=.45,
            title="Distribusi Pagu berdasarkan IKU",
        )
        st.plotly_chart(fig, use_container_width=True)

    st.dataframe(unit_summary, use_container_width=True, hide_index=True)

with tab2:
    filtered["Serapan Program (%)"] = (
        filtered["Realisasi"]
        .div(filtered["Pagu"].replace(0, pd.NA))
        .mul(100)
        .fillna(0)
        .round(1)
    )
    warning = filtered[
        (filtered["Status Kegiatan"] != "Selesai")
        | (filtered["Serapan Program (%)"] < 50)
    ].copy()
    warning["Sisa Hari"] = (
        warning["Batas Waktu"] - pd.Timestamp.today().normalize()
    ).dt.days
    warning = warning.sort_values(["Sisa Hari", "Serapan Program (%)"])

    if warning.empty:
        st.success("Tidak ada program yang memerlukan peringatan.")
    else:
        st.dataframe(
            warning[
                [
                    "Unit",
                    "Program",
                    "IKU",
                    "Pagu",
                    "Realisasi",
                    "Serapan Program (%)",
                    "Status Kegiatan",
                    "Batas Waktu",
                    "Sisa Hari",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

with tab3:
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    download_csv(filtered, "data_rkat_terfilter.csv")
