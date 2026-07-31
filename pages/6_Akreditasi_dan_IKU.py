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
    sidebar_brand,
)

apply_page_config("Akreditasi dan IKU", "✅")
sidebar_brand()
page_header(
    "Akreditasi dan IKU",
    "Kesiapan LED–LKPS, kelengkapan dokumen, masa berlaku akreditasi, dan ketercapaian IKU.",
    "✅",
)
demo_notice()

required = {
    "Program Studi",
    "Peringkat",
    "Berlaku Sampai",
    "Kelengkapan LED (%)",
    "Kelengkapan LKPS (%)",
    "Dokumen Pendukung (%)",
    "IKU Tercapai",
    "Total IKU",
    "PIC",
}
df = dataset_from_sidebar(
    "Unggah data akreditasi",
    "data_akreditasi.csv",
    required,
    key="upload_akreditasi",
    parse_dates=["Berlaku Sampai"],
)

for col in [
    "Kelengkapan LED (%)",
    "Kelengkapan LKPS (%)",
    "Dokumen Pendukung (%)",
    "IKU Tercapai",
    "Total IKU",
]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

df["Berlaku Sampai"] = pd.to_datetime(df["Berlaku Sampai"], errors="coerce")
df["Sisa Hari"] = (
    df["Berlaku Sampai"] - pd.Timestamp.today().normalize()
).dt.days
df["Capaian IKU (%)"] = (
    df["IKU Tercapai"]
    .div(df["Total IKU"].replace(0, pd.NA))
    .mul(100)
    .fillna(0)
    .round(1)
)
df["Rata-rata Kelengkapan (%)"] = df[
    ["Kelengkapan LED (%)", "Kelengkapan LKPS (%)", "Dokumen Pendukung (%)"]
].mean(axis=1).round(1)

with st.sidebar:
    st.markdown("---")
    programs = sorted(df["Program Studi"].unique())
    selected_programs = st.multiselect("Program Studi", programs, default=programs)

filtered = df[df["Program Studi"].isin(selected_programs)].copy()

if filtered.empty:
    st.warning("Tidak ada data sesuai filter.")
    st.stop()

avg_completion = filtered["Rata-rata Kelengkapan (%)"].mean()
iku_achieved = filtered["IKU Tercapai"].sum()
iku_total = filtered["Total IKU"].sum()
iku_percent = percentage(iku_achieved, iku_total)
urgent = int((filtered["Sisa Hari"] <= 365).sum())
expired = int((filtered["Sisa Hari"] < 0).sum())

cols = st.columns(5)
cols[0].metric("Kelengkapan Rata-rata", f"{avg_completion:.1f}%")
cols[1].metric("Capaian IKU", f"{iku_percent:.1f}%")
cols[2].metric("IKU Tercapai", f"{number(iku_achieved)}/{number(iku_total)}")
cols[3].metric("≤ 1 Tahun", number(urgent))
cols[4].metric("Kedaluwarsa", number(expired))

tab1, tab2, tab3 = st.tabs(["Kesiapan", "Peringatan", "Data & Ekspor"])

with tab1:
    readiness = filtered.melt(
        id_vars="Program Studi",
        value_vars=[
            "Kelengkapan LED (%)",
            "Kelengkapan LKPS (%)",
            "Dokumen Pendukung (%)",
            "Capaian IKU (%)",
        ],
        var_name="Komponen",
        value_name="Persentase",
    )
    fig = px.bar(
        readiness,
        x="Program Studi",
        y="Persentase",
        color="Komponen",
        barmode="group",
        text_auto=".1f",
        range_y=[0, 100],
        title="Kesiapan Akreditasi dan IKU",
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        filtered[
            [
                "Program Studi",
                "Peringkat",
                "Berlaku Sampai",
                "Sisa Hari",
                "Kelengkapan LED (%)",
                "Kelengkapan LKPS (%)",
                "Dokumen Pendukung (%)",
                "Capaian IKU (%)",
                "PIC",
            ]
        ],
        use_container_width=True,
        hide_index=True,
    )

with tab2:
    warning = filtered[
        (filtered["Sisa Hari"] <= 365)
        | (filtered["Rata-rata Kelengkapan (%)"] < 80)
        | (filtered["Capaian IKU (%)"] < 80)
    ].sort_values(["Sisa Hari", "Rata-rata Kelengkapan (%)"])

    if warning.empty:
        st.success("Tidak ada peringatan prioritas berdasarkan aturan simulasi.")
    else:
        st.dataframe(
            warning[
                [
                    "Program Studi",
                    "Berlaku Sampai",
                    "Sisa Hari",
                    "Rata-rata Kelengkapan (%)",
                    "Capaian IKU (%)",
                    "PIC",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

with tab3:
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    download_csv(filtered, "data_akreditasi_iku_terfilter.csv")
