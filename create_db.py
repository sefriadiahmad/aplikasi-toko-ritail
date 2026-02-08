import mysql.connector
from mysql.connector import errorcode
from dotenv import load_dotenv
import os

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")

TABLES = {}
TABLES['produk'] = (
    "CREATE TABLE IF NOT EXISTS produk ("
    "  id_produk VARCHAR(4) PRIMARY KEY,"
    "  nama_produk VARCHAR(255) NOT NULL,"
    "  kategori VARCHAR(100) NOT NULL,"
    "  harga DECIMAL(12,2) NOT NULL,"
    "  stok INT NOT NULL DEFAULT 0,"
    "  keterangan VARCHAR(300) NOT NULL"
    ") ENGINE=InnoDB"
)

TABLES['transaksi'] = (
    "CREATE TABLE IF NOT EXISTS transaksi ("
    "  id_transaksi INT AUTO_INCREMENT PRIMARY KEY,"
    "  id_produk VARCHAR(4) NOT NULL,"
    "  tgl_transaksi DATETIME NOT NULL,"
    "  jumlah INT NOT NULL,"
    "  diskon DECIMAL(5,2) DEFAULT 0.0,"
    "  total_harga DECIMAL(12,2) NOT NULL,"
    "  FOREIGN KEY (id_produk) REFERENCES produk(id_produk) ON DELETE RESTRICT ON UPDATE CASCADE"
    ") ENGINE=InnoDB"
)

def main():
    try:
        cnx = mysql.connector.connect(user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
        cursor = cnx.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} DEFAULT CHARACTER SET 'utf8mb4'")
        print(f"Database '{DB_NAME}' ready.")
        cnx.database = DB_NAME

        for name, ddl in TABLES.items():
            try:
                print(f"Creating table {name} Berhasil")
                cursor.execute(ddl)
            except mysql.connector.Error as err:
                print(err.msg)

    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            print("Periksa kembali username atau password database Anda")
        else:
            print(err)

if __name__ == "__main__":
    main()