from sqlite3 import connect

def main():
    """
    Создает базу данных SQLite и таблицу posts.
    Таблица содержит поля:
    - id: уникальный идентификатор (автоинкремент)
    - title: заголовок поста, уникальный
    - content: содержание поста
    - created_at: дата и время создания (строка)
    """
    conn = connect("test.sqlite3")
    cur = conn.cursor()

    # Создаем таблицу posts с ограничением уникальности по полю title
    cur.execute("""
    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT UNIQUE NOT NULL,
        content TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)
    conn.commit()  # сохраняем изменения
    conn.close()  # закрываем соединение

if __name__ == "__main__":
    main()
    print("База данных и таблица posts созданы (если не существовали)")

"""
1. Важно добавить AUTOINCREMENT к полю id, чтобы оно автоматически увеличивалось при каждой вставке строки.
2. IF NOT EXISTS гарантирует, что таблица не будет создана повторно, если уже есть.
"""