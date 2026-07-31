from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from utils import (
    DATA_DIR,
    apply_page_config,
    demo_notice,
    download_csv,
    page_header,
    sidebar_brand,
)

apply_page_config("Pusat Data", "🗂️")
sidebar_brand()
page_header(
    "Pusat Data dan Kamus Indikator",
    "Daftar sumber data, struktur kolom, frekuensi pembaruan, serta penanggung jawab.",
    "🗂️",
)
demo_notice()

dictionary = pd.read_csv(DATA_DIR / "kamus_indikator.csv")

st.markdown("### Kamus Indikator")
module = st.multiselect(
    "Filter Modul",
    options=sorted(dictionary["Modul"].unique()),
    default=sorted(dictionary["Modul"].unique()),
)
filtered = dictionary[dictionary["Modul"].isin(module)]
st.dataframe(filtered, use_container_width=True, hide_index=True)
download_csv(filtered, "kamus_indikator_fiss.csv")

st.markdown("### Berkas Data Bawaan")
files = [
    "data_pmb_fiss.csv",
    "data_rkat.csv",
    "data_sdm.csv",
    "data_akademik.csv",
    "data_tridarma.csv",
    "data_akreditasi.csv",
]
for filename in files:
    path = DATA_DIR / filename
    df = pd.read_csv(path)
    with st.expander(f"{filename} — {len(df)} baris"):
        st.write("Kolom:", ", ".join(df.columns))
        st.dataframe(df.head(8), use_container_width=True, hide_index=True)
        download_csv(df, filename, label=f"Unduh {filename}")

st.markdown(
    """
    ### Tata Kelola yang Disarankan

    Setiap indikator harus memiliki definisi tunggal, sumber data resmi,
    penanggung jawab, validator, jadwal pembaruan, dan aturan akses.
    Data mahasiswa, keuangan, serta SDM tidak boleh dipublikasikan secara
    terbuka sebelum sistem login dan izin institusi tersedia.
    """
)
