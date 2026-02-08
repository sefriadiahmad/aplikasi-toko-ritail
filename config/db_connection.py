import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

load_dotenv()

def  get_conn():
    try:
        db_connec = mysql.connector.connect(
            host=os.getenv('DB_HOST','localhost'),
            user=os.getenv('DB_USER','root'),
            password=os.getenv('DB_PASWORD',''),
            database=os.getenv('DB_NAME','asepkomputer_db')
        )
        if db_connec.is_connected():
            print("Koneksi ke database Berhasil")
            return db_connec
    except Error as e :
        print("Error Saat Menghubungkan Ke Mysql: {e}")
        return None
    
def main():
    db_connec = get_conn()
    if db_connec:
        cursor = None
        try:
            cursor = db_connec.cursor()
            cursor.execute("Select Database();")
            db_name = cursor.fetchone()
            if db_name:
                print(f"Anda terhubung ke database:  {db_name[0]}")
            else:
                print("Tidak dapat mengambil nama database.")
        except Error as e :
            print(f"Error saat menjalankan query: {e}")
        finally:
            if cursor:
                cursor.close()
            if db_connec.is_connected():
                db_connec.close()

if __name__ == "__main__":
    main()