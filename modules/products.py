import streamlit as st
import pandas as pd
from config.db_connection import get_conn
from datetime import datetime

def get_all_products():
    conn = get_conn()
    df = pd.read_sql("SELECT * FROM produk ORDER BY id_produk DESC", conn)
    # Hapus index bawaan Pandas & Format kolom Harga
    df = df.reset_index(drop=True)
    df["harga"] = df["harga"].apply(lambda x: f"Rp. {x:,.0f}".replace(",", "."))
    conn.close()
    return df

def insert_product(idp, nama, kategori, harga, stok, keterangan):
    conn = get_conn()
    cursor = conn.cursor()
    sql = "INSERT INTO produk (id_produk, nama_produk, kategori, harga, stok, keterangan) VALUES (%s,%s,%s,%s,%s,%s)"
    cursor.execute(sql, (idp, nama, kategori, harga, stok, keterangan))
    conn.commit()
    cursor.close()
    conn.close()

def update_product(idp, nama, kategori, harga, stok, keterangan):
    conn = get_conn()
    cursor = conn.cursor()
    sql = "UPDATE produk SET nama_produk=%s, kategori=%s, harga=%s, stok=%s, keterangan=%s WHERE id_produk=%s"
    cursor.execute(sql, (nama, kategori, harga, stok, keterangan, idp))
    conn.commit()
    cursor.close()
    conn.close()

def delete_product(idp):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM transaksi WHERE id_produk = %s", (idp,))
    if cursor.fetchone()[0] > 0:
        cursor.close()
        conn.close()
        return False, "Produk sedang digunakan di tabel transaksi. Harap hapus transaksi terlebih dahulu."
    cursor.execute("DELETE FROM produk WHERE id_produk=%s", (idp,))
    conn.commit()
    cursor.close()
    conn.close()
    return True, "Produk berhasil dihapus."

# Filter pencarian
def show():
    st.write("# Manajemen Produk")
    df = get_all_products()
    q = st.text_input("Cari berdasarkan nama atau ID produk")
    if q:
        try:
            df = df[(df['id_produk']).str.contains(q, case=False) | (df['nama_produk'].str.contains(q, case=False))]
        except:
            df = df[df['nama_produk'].str.contains(q, case=False)]
    st.write("Daftar Produk")
    st.dataframe(df, hide_index=True,
                 use_container_width=True, 
                 column_config={'id_produk': 'ID Produk',
                                'nama_produk': 'Nama Produk', 
                                'kategori': 'Kategori', 
                                'harga': 'Harga',
                                'stok': 'Stok',
                                'keterangan': 'Keterangan'})

    # Tambah produk baru
    st.write("---")
    st.markdown("## Tambahkan Produk Baru")
    with st.expander("Klik disini untuk menambahkan produk baru"):
        with st.form("tambah_produk", clear_on_submit=True):
            idp = st.text_input("ID Produk")
            nama = st.text_input("Nama Produk")
            kategori = st.text_input("Kategori")
            harga = st.text_input("Harga (angka saja)")
            stok = st.number_input("Stok", min_value=0, step=1, value=1)
            keterangan = st.text_area("Keterangan (opsional)")
            submitted = st.form_submit_button("Tambah Produk")
            if submitted:
                # validasi
                try:
                    harga_val = float(harga)
                    if harga_val < 0:
                        st.error("Harga tidak boleh negatif.")
                    elif stok < 0:
                        st.error("Stok tidak boleh negatif.")
                    else:
                        insert_product(idp, nama, kategori, harga_val, int(stok), keterangan)
                        st.success("Produk berhasil ditambahkan.")
                except ValueError:
                    st.error("Harga harus berupa angka.")

    # Edit / Hapus produk
    st.write("---")
    st.markdown("## Edit / Hapus Produk")
    col1, col2 = st.columns([2,1])
    # Edit produk
    with col1:
        selected = st.selectbox("Pilih produk untuk edit", options=df['id_produk'].astype(str).tolist() if not df.empty else [])
        if selected:
            sel_id = str(selected)
            row = df[df['id_produk']==sel_id].iloc[0]
            with st.form("edit_produk"):
                en_id = st.text_input("ID Produk - (Tidak dapat diubah)", value=row['id_produk'], disabled=True)
                en_nama = st.text_input("Nama Produk", value=row['nama_produk'])
                en_kategori = st.text_input("Kategori", value=row['kategori'])
                en_harga = st.text_input("Harga", value=str(row['harga']))
                en_stok = st.number_input("Stok", min_value=0, value=int(row['stok']))
                en_keterangan = st.text_area("Keterangan", value=row.get('keterangan',''))
                upd = st.form_submit_button("Update Produk")
                if upd:
                    try:
                        harga_val = float(en_harga)
                        if harga_val < 0 or en_stok < 0:
                            st.error("Harga/Stok tidak boleh negatif.")
                        else:
                            update_product(sel_id, en_id, en_nama, en_kategori, harga_val, int(en_stok), en_keterangan)
                            st.success("Produk berhasil diupdate.")
                    except ValueError:
                        st.error("Harga harus angka.")
    # Hapus produk
    with col2:
        st.markdown("## Hapus Produk")
        id_del = st.selectbox("Pilih ID produk yang ingin dihapus", options=df['id_produk'].astype(str).tolist() if not df.empty else [])
        if st.button("Hapus Produk"):
            ok, msg = delete_product(id_del)
            if ok:
                st.success(msg)
            else:
                st.error(msg)
        st.info("Tindakan Tidak Dapat Dibatalkan!")
        st.markdown("**Peringatan:** Menghapus produk yang masih memiliki transaksi akan menyebabkan error. Harap hapus transaksi terkait terlebih dahulu.")