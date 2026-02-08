import streamlit as st
import pandas as pd
from config.db_connection import get_conn
import plotly.express as px
from datetime import datetime

def fetch_data():
    conn = get_conn()
    df_prod = pd.read_sql("SELECT * FROM produk", conn)
    df_trans = pd.read_sql("""
        SELECT t.*, p.nama_produk, p.kategori 
        FROM transaksi t 
        JOIN produk p ON t.id_produk = p.id_produk
    """, conn, parse_dates=['tgl_transaksi'])
    conn.close()

    # DF copy untuk tampilan saja (format Rp)
    df_prod_view = df_prod.copy()
    df_trans_view = df_trans.copy()
    df_prod_view["harga"] = df_prod_view["harga"].apply(lambda x: f"Rp. {x:,.0f}".replace(",", "."))
    df_trans_view["total_harga"] = df_trans_view["total_harga"].apply(lambda x: f"Rp. {x:,.0f}".replace(",", "."))
    return df_prod, df_trans, df_prod_view, df_trans_view

def show():
    st.write("# Dashboard")
    df_prod, df_trans, df_prod_view, df_trans_view = fetch_data()
    total_produk = len(df_prod)
    jumlah_transaksi = len(df_trans)
    total_pendapatan = df_trans['total_harga'].sum() if not df_trans.empty else 0

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Produk", total_produk)
    c2.metric("Jumlah Transaksi", jumlah_transaksi)
    c3.metric("Total Pendapatan", f"Rp {total_pendapatan:,.0f}".replace(",", "."))
    st.markdown("---")

    # PRODUK TERLARIS DAN VISUALISASI PENJUALAN
    st.markdown("### Visualisasi Penjualan")
    if not df_trans.empty:
        top = (
            df_trans.groupby("nama_produk")
            .agg(jumlah_terjual=('jumlah', 'sum'))
            .reset_index()
            .sort_values("jumlah_terjual", ascending=False)
            .head(10)
        )
        fig_top = px.bar(
            top,
            x="nama_produk",
            y="jumlah_terjual",
            title="Produk Terlaris (Top 10)",
            labels={"nama_produk": "Produk", "jumlah_terjual": "Jumlah Terjual"}
        )
        st.plotly_chart(fig_top, use_container_width=True)
    else:
        st.info("Belum ada data transaksi untuk menampilkan produk terlaris.")

    # PENJUALAN PER KATEGORI
    if not df_trans.empty:
        cat = df_trans.groupby("kategori").agg(total=('jumlah', 'sum')).reset_index()
        fig_cat = px.pie(
            cat,
            values='total',
            names='kategori',
            title="Total Penjualan per Kategori"
        )
        st.plotly_chart(fig_cat, use_container_width=True)

    # TREN PENJUALAN
    st.markdown("#### Tren Penjualan Periode (Daily, Weekly, Monthly)")
    periode = st.selectbox("Pilih periode agregasi", ["Harian", "Mingguan", "Bulanan"])

    if not df_trans.empty:
        df_trans['date'] = df_trans['tgl_transaksi'].dt.date
        if 'date' in df_trans.columns:
            df_trans = df_trans.drop(columns=['date'])

        if periode == "Harian":
            df_trend = df_trans.groupby(df_trans['tgl_transaksi'].dt.date).agg(
                total=('total_harga', 'sum')
            ).reset_index()
            df_trend = df_trend.rename(columns={'tgl_transaksi': 'date'})
            xcol = 'date'

        elif periode == "Mingguan":
            df_trend = (
                df_trans.set_index('tgl_transaksi')
                .resample('W')['total_harga']
                .sum()
                .reset_index()
                .rename(columns={'total_harga': 'total'})
            )
            xcol = 'tgl_transaksi'

        else:  # Bulanan
            df_trend = (
                df_trans.set_index('tgl_transaksi')
                .resample('M')['total_harga']
                .sum()
                .reset_index()
                .rename(columns={'total_harga': 'total'})
            )
            xcol = 'tgl_transaksi'

        fig_trend = px.line(
            df_trend,
            x=xcol,
            y='total',
            title=f"Trend Penjualan - {periode}"
        )
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("Belum ada data transaksi untuk menampilkan tren penjualan.")

    # TABEL RINGKASAN
    st.markdown("---")
    st.markdown("### Tabel Ringkasan")
    with st.expander("Lihat ringkasan data produk & transaksi"):
        st.write("")
        st.write("Tabel Produk")
        st.dataframe(
            df_prod_view,
            hide_index=True,
            use_container_width=True,
            column_config={
                'id_produk': 'ID Produk',
                'nama_produk': 'Nama Produk',
                'kategori': 'Kategori',
                'harga': 'Harga',
                'stok': 'Stok',
                'keterangan': 'Keterangan'
            }
        )
        st.write("")
        st.write("Tabel Transaksi")
        st.dataframe(
            df_trans_view,
            hide_index=True,
            use_container_width=True,
            column_config={
                'id_transaksi': 'ID Transaksi',
                'id_produk': 'ID Produk',
                'tgl_transaksi': 'Tanggal Transaksi',
                'jumlah': 'Jumlah',
                'diskon': 'Diskon (%)',
                'total_harga': 'Total Harga',
                'nama_produk': 'Nama Produk',
                'kategori': 'Kategori'
            }
        )