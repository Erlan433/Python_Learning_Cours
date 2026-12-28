# Первое приложение на FastAPI

`GET /` возвращает приветствие в формате JSON. Проект также поддерживает CRUD для товаров и загрузку изображений с HTML-страницы.

## Запуск в PowerShell

Из корня репозитория установи зависимости в существующее окружение `.venv` и запусти сервер.

```powershell
Set-Location .\FastAPI-App
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -B -m uvicorn main:app
```

## 1. CRUD для товаров

Открой [Swagger UI](http://127.0.0.1:8000/docs). Для каждого запроса разверни нужный маршрут, нажми **Try it out**, заполни поля и нажми **Execute**.

1. Отправь в `POST /items/` JSON из примера ниже. Сервер вернёт HTTP 200, поля товара и адрес созданной записи в заголовке `Location`.
2. Вызови `GET /items/` и возьми `id` из списка. Передай его в `GET /items/{item_id}`, чтобы получить одну запись.
3. Вызови `PUT /items/{item_id}` с тем же идентификатором, названием и новой ценой. Проверь изменение через GET.
4. Вызови `DELETE /items/{item_id}`. Сервер вернёт HTTP 204. Повторный GET для этого идентификатора вернёт HTTP 404. PUT и DELETE для отсутствующего элемента также возвращают HTTP 404.

```json
{
  "name": "Книга",
  "price": 499.9
}
```

Pydantic проверяет поля `name` и `price`. Например, отправь `{"name": "Книга", "price": "abc"}` и проверь, что сервер вернул HTTP 422. Товары хранятся в памяти и сбрасываются при перезапуске.

## 2. HTML-шаблон и CSS

Открой [страницу загрузки](http://127.0.0.1:8000/upload). FastAPI формирует её из шаблона Jinja2 `templates/upload.html`. В браузере можно отдельно открыть [файл стилей](http://127.0.0.1:8000/static/style.css) из папки `static`.

## 3. Загрузка изображений

1. На странице загрузки выбери PNG или JPG размером до 5 МБ и нажми **Загрузить**.
2. Страница покажет имя сохранённого файла. Найди его в папке `FastAPI-App/uploads`, которая создаётся при первой успешной загрузке.
3. Для проверки на сервере попробуй отправить текстовый файл через `POST /upload` в Swagger UI. Сервер вернёт HTTP 415. Для файла больше 5 МБ сервер вернёт HTTP 413.

Pillow проверяет формат и декодирует изображение. Сервер создаёт своё имя с расширением по формату файла, поэтому одинаковые исходные имена сохраняются отдельно.

## Учебные материалы

- [CRUD в FastAPI — GeeksforGeeks](https://www.geeksforgeeks.org/python/fastapi-crud-operations/)
- [Шаблоны, статические файлы и UploadFile — GeeksforGeeks](https://www.geeksforgeeks.org/python/fastapi-interview-questions-and-answers/)
- [Первые шаги — FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/) и [тело запроса — FastAPI](https://fastapi.tiangolo.com/tutorial/body/)
