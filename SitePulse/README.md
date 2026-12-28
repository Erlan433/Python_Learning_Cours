# SitePulse

Учебное API для хранения героев. Модель `Hero` содержит идентификатор `id`, имя `name`, необязательный возраст `age` и тайное имя `secret_name`. При запуске сервер создаёт файл SQLite `database.db` в текущей папке и таблицу `hero`, если их ещё нет.

## Запуск в PowerShell

Из корня репозитория выполни команды с существующим окружением `.venv`.

```powershell
Set-Location .\SitePulse
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -B -m uvicorn main:app --port 8003
```

## Проверка в Swagger UI

Открой [http://127.0.0.1:8003/docs](http://127.0.0.1:8003/docs). Разверни нужный маршрут и нажми **Try it out**, затем **Execute**.

1. В `POST /heroes/` отправь JSON ниже. Ответ с кодом HTTP 200 содержит созданного героя и его `id`.
2. В `GET /heroes/` проверь, что герой появился в списке. Параметры `offset` и `limit` позволяют просматривать список по частям.
3. Введи полученный `id` в `GET /heroes/{hero_id}`. Чтобы проверить сохранение данных, останови сервер через **Ctrl+C**, запусти его той же командой из той же папки и повтори запрос.
4. Введи тот же `id` в `DELETE /heroes/{hero_id}`. Ответ будет `{"ok": true}`. Повторный GET или DELETE для этого идентификатора вернёт HTTP 404.

```json
{
  "name": "Капитан Маяк",
  "age": 32,
  "secret_name": "Алекс Волков"
}
```

Проект основан на базовом примере из [официального руководства FastAPI по SQL-базам данных](https://fastapi.tiangolo.com/tutorial/sql-databases/).
