import mysql.connector

DB_HOST = 'localhost'
DB_USER = 'root'
DB_PASSWORD = 'Zaq1@zaq1'
DB_NAME = 'tech_compare_db'

def get_db_connection():
    try:
        con = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        return con
    except mysql.connector.Error as err:
        print(f"Error connecting to database: {err}")
        return None

