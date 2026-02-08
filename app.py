import streamlit as st
from streamlit_option_menu import option_menu
from modules import dashboard, products, sales, about
from PIL import Image

st.set_page_config(page_title="Asep Komputer", layout="wide", page_icon="💻")

# header with logo (logo kanan di atas menu title)
col1, col2 = st.columns([1,10])
with col1:
    st.write("")
    st.write("")
    st.image("assets/logo.png", width=70)
with col2:
    st.title("Asep Komputer — Toko Komputer")
    st.write(" Jalan Singosari No. 14 RT. 26 Kel. Talang Banjar, Kec. Jambi Timur, Kota Jambi")

st.markdown("---")

with st.sidebar:
    st.write("")
    st.write("### Selamat Datang Di Toko Asep Komputer!")
    selected = option_menu(
        menu_title="Asep Komputer",
        menu_icon="person-circle",
        orientation="vertical",
        options=["Dashboard", "Produk", "Transaksi", "About"],
        icons=["speedometer2", "box-seam", "cart", "info-circle"],
        default_index=0,
    )
    st.write("Semoga Hari Anda Menyenangkan!")
    st.markdown("---")
    st.caption("Versi 1.0.0 — Toko Komputer")

# konten utama berdasarkan pilihan menu 
if selected == "Dashboard":
    dashboard.show()
elif selected == "Produk":
    products.show()
elif selected == "Transaksi":
    sales.show()
elif selected == "About":
    about.show()