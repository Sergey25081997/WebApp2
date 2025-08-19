from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
from sqlite3 import connect, IntegrityError
from typing import List

app = FastAPI()

class CreatePostSchema(BaseModel):
    """
    Модель данных, которую пользователь отправляет при создании поста.
    
    Атрибуты:
        title (str): Заголовок поста, должен быть уникальным в базе.
        content (str): Содержимое (текст) поста.
    """
    title: str    # Заголовок поста, уникальный
    content: str  # Содержание поста

class PostSchema(CreatePostSchema):
    """
    Модель поста для ответа клиенту.
    Включает поля из CreatePostSchema и дополнительно:
    
    Атрибуты:
        id (int): Уникальный идентификатор поста в базе.
        created_at (datetime): Время создания поста.
    """
    id: int
    created_at: datetime

@app.post("/posts", response_model=PostSchema)
async def create_post(post_data: CreatePostSchema) -> PostSchema:
    """
    Создает новый пост в базе данных.
    Сохраняет в SQLite заголовок, содержание и время создания.
    Если заголовок уже используется, возвращает ошибку HTTP 400.

    Аргументы:
        post_data (CreatePostSchema): Данные поста, переданные пользователем.

    Возвращает:
        PostSchema: Полные данные только что созданного поста,
                    включая id и время создания.
    """
    # Открываем соединение с базой данных SQLite (файл test.sqlite3)
    conn = connect("test.sqlite3")
    cur = conn.cursor()

    try:
        # Вставляем новый пост с текущим временем (в формате ISO)
        cur.execute(
            "INSERT INTO posts (title, content, created_at) VALUES (?, ?, ?)",
            (post_data.title, post_data.content, datetime.now().isoformat())
        )
        conn.commit()  # Сохраняем изменения в базе
    except IntegrityError:
        # Если title уже существует (нарушение уникального ограничения), возвращаем ошибку 400
        raise HTTPException(status_code=400, detail="title already taken")

    # Получаем данные только что созданной записи (по уникальному заголовку)
    cur.execute(
        "SELECT id, title, content, created_at FROM posts WHERE title = ?",
        (post_data.title,)
    )
    row = cur.fetchone()
    conn.close()  # Закрываем соединение с базой данных

    # Возвращаем объект PostSchema с преобразованием created_at из строки в datetime
    return PostSchema(
        id=row[0],
        title=row[1],
        content=row[2],
        created_at=datetime.fromisoformat(row[3])
    )

@app.get("/posts", response_model=List[PostSchema])
async def get_all_posts() -> List[PostSchema]:
    """
    Возвращает список всех постов из базы данных.

    Возвращает:
        List[PostSchema]: Список постов, каждый с id, заголовком,
                          содержимым и временем создания.
    """
    conn = connect("test.sqlite3")  # Открываем соединение с базой
    cur = conn.cursor()

    cur.execute("SELECT id, title, content, created_at FROM posts")
    rows = cur.fetchall()  # Получаем все записи из таблицы
    conn.close()           # Закрываем соединение

    posts = []
    # Преобразуем каждую строку из базы в объект PostSchema
    for row in rows:
        posts.append(PostSchema(
            id=row[0],
            title=row[1],
            content=row[2],
            created_at=datetime.fromisoformat(row[3])  # Преобразуем из строки в datetime
        ))

    return posts
"""
1. Pydantic модели (CreatePostSchema и PostSchema) задают структуру данных, что должен отправлять и что принимает наш API. Это помогает FastAPI делать валидацию и автоматически создавать документацию.
2. Метод create_post обрабатывает HTTP POST запрос, добавляя новый пост в базу. Мы используем SQLite, подключаясь к файлу test.sqlite3.
3. Для времени создания мы используем datetime.now().isoformat() — это текстовое представление даты и времени, удобное для хранения в базе.
4. Если пытаемся добавить пост с заголовком, который уже есть в базе, возникает ошибка IntegrityError. Мы перехватываем ее и возвращаем клиенту ошибку 400 (плохой запрос) с понятным сообщением.
5. Метод get_all_posts обрабатывает HTTP GET запрос и возвращает все посты из таблицы.
6. Для удобства и безопасности соединение с базой открывается и закрывается внутри каждого запроса.
7. Время создания поста в базе хранится строкой, поэтому при возвращении мы преобразуем её обратно в объект datetime.
"""