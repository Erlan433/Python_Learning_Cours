# Первое приложение на FastAPI

`GET /` возвращает приветствие в формате JSON. `POST /items/` принимает название и цену товара, проверяет их типы и возвращает полученные данные.

## Запуск в PowerShell

Из корня репозитория установи зависимости в существующее окружение `.venv` и запусти сервер.

```powershell
Set-Location .\FastAPI-App
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -B -m uvicorn main:app
```

## Проверка в Swagger UI

Открой [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

1. Разверни `GET /`, нажми **Try it out**, затем **Execute**. Ожидаемый ответ — HTTP 200 и `{"message": "Hello World"}`.
2. Разверни `POST /items/`, нажми **Try it out**, введи JSON ниже и нажми **Execute**. Ожидаемый ответ — HTTP 200 и тот же товар.

```json
{
  "name": "Книга",
  "price": 499.9
}
```

Примеры взяты из официального руководства FastAPI. [Первые шаги](https://fastapi.tiangolo.com/tutorial/first-steps/) · [Тело запроса](https://fastapi.tiangolo.com/tutorial/body/)
