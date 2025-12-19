import psycopg2

try:
    conn = psycopg2.connect(
        dbname="clothing_rental_db",
        user="myuser",
        password="3520",
        host="localhost",
        port="5432"
    )
    print("Подключение к БД успешно!")
    conn.close()
except Exception as e:
    print(f"Ошибка подключения: {e}")