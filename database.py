import mysql.connector
from mysql.connector import Error

def create_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='vehicle_repair_db',
            user='root',  # Change as per your MySQL setup
            password='#Sumi2007'   # Change as per your MySQL setup
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None