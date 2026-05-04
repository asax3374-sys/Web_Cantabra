import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",        # Cambia tu contraseña aquí
        database="cantabra_db"
    )