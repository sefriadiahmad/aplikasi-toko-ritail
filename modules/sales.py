import streamlit as st
import pandas as pd
from config.db_connection import get_conn
from datetime import datetime

def get_products_df():
    conn = get_conn()
    df = pd.read_sql("SELECT * FROM produk ORDER BY nama_produk", conn)
    conn.close()
    return df

def insert_transaction(id_produk, tgl, jumlah, diskon, total_harga):
    conn = get_conn()
    cursor = conn.cursor()
    add = ("INSERT INTO transaksi (id_produk, tgl_transaksi, jumlah, diskon, total_harga) VALUES (%s,%s,%s,%s,%s)")
    cursor.execute(add, (id_produk, tgl, jumlah, diskon, total_harga))

    # update stok produk otomatis ketika transaksi dibuat
    cursor.execute("UPDATE produk SET stok = stok - %s WHERE id_produk = %s", (jumlah, id_produk))
    conn.commit()
    cursor.close()
    conn.close()

def show():
    st.write("# Transaksi (Kasir)")
    df_prod = get_products_df()
    if df_prod.empty:
        st.warning("Belum ada produk. Tambahkan produk dulu di menu Produk.")
        return

    prod_map = {row['nama_produk']: row for idx,row in df_prod.iterrows()}
    options = df_prod['nama_produk'].tolist()
    nama_produk = st.selectbox("Pilih Produk", options)
    row = prod_map[nama_produk]
    # menampikan format Rp pada harga
    harga_format = f"Rp. {row['harga']:,.0f}".replace(",", ".")
    stok_format = f"{int(row['stok']):,}"
    st.info(f"Harga: {harga_format} | Stok Tersedia: {stok_format}")
    
    # form input transaksi
    with st.form("kasir_form"):
        jumlah = st.number_input("Jumlah", min_value=1, max_value=int(row['stok']), value=1)
        diskon = st.number_input("Diskon (%)", min_value=0.0, max_value=100.0, value=0.0, step=0.1)
        tgl = st.date_input("Tanggal Transaksi", value=datetime.now().date())
        submit = st.form_submit_button("Simpan Transaksi")
        if submit:
            # validasi stok
            if jumlah > row['stok']:
                st.error("Stok tidak cukup. Periksa kembali jumlah.")
            else:
                harga_total = float(row['harga']) * int(jumlah)
                total_after_diskon = harga_total * (1 - diskon/100.0)
                insert_transaction(str(row['id_produk']), datetime.combine(tgl, datetime.now().time()), int(jumlah), float(diskon), float(total_after_diskon))
                # notif
                st.toast("Transaksi Berhasil!", icon="✅")

    # menampilkan transaksi terakhir
    st.write("---")
    st.markdown("### Transaksi Terakhir")
    conn = get_conn()
    df_trans = pd.read_sql("SELECT t.*, p.nama_produk FROM transaksi t JOIN produk p ON t.id_produk=p.id_produk ORDER BY t.id_transaksi DESC LIMIT 20", conn, parse_dates=['tgl_transaksi'])
    df_trans["total_harga"] = df_trans["total_harga"].apply(lambda x: f"Rp. {x:,.0f}".replace(",", "."))
    conn.close()
    if df_trans.empty:
        st.info("Belum ada transaksi.")
    else:
        st.dataframe(df_trans, 
                     hide_index=True, 
                     use_container_width=True, 
                     column_config={'id_transaksi': 'ID Transaksi', 
                                    'id_produk': 'ID Produk', 
                                    'tgl_transaksi': 'Tanggal Transaksi', 
                                    'jumlah': 'Jumlah', 'diskon': 'Diskon (%)', 
                                    'total_harga': 'Total Harga', 
                                    'nama_produk': 'Nama Produk'})