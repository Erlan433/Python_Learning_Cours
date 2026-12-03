# Blog-App

Учебное приложение на Flask. При входе оно читает пользователя из MySQL, проверяет пароль по хешу и сохраняет имя пользователя в сессии.

## 1. Создай базу в MySQL Workbench

1. Открой подключение к локальному MySQL. Если подключения ещё нет, нажми **+** рядом с **MySQL Connections**, выбери **Standard (TCP/IP)**, укажи адрес, порт и имя пользователя MySQL. Нажми **Test Connection** и введи пароль. Обычно локальный адрес — `127.0.0.1`, порт — `3306`. Сверь их со своим подключением. [Настройки подключения в MySQL Workbench](https://dev.mysql.com/doc/workbench/en/wb-mysql-connections-methods-standard.html)
2. Через **File → Run SQL Script** выбери `Blog-App/schema.sql` и запусти скрипт под учётной записью с правом создавать базу и таблицу. Обнови список **Schemas** и проверь, что появилась `flask_auth → Tables → users`. Повторный запуск сохраняет существующую базу и записи. [Выполнение SQL-скриптов в MySQL Workbench](https://dev.mysql.com/doc/workbench/en/wb-what-is-new-62.html)
3. Выбери учётную запись MySQL для Python. Ей нужны права `SELECT` на `flask_auth.users` для чтения и `INSERT` для добавления тестовых записей. Если у аккаунта этих прав нет, попроси администратора MySQL их выдать.

## 2. Настрой подключение

Открой PowerShell в корне `Python_Learning_Cours`. Выполни команды в одном окне. Подставь адрес и порт из Workbench, если они отличаются.

```powershell
.\.venv\Scripts\python.exe -m pip install -r .\Blog-App\requirements.txt
$env:BLOG_DB_HOST = '127.0.0.1'
$env:BLOG_DB_PORT = '3306'
$env:BLOG_DB_NAME = 'flask_auth'
$env:BLOG_DB_USER = Read-Host 'Имя пользователя MySQL'
$env:BLOG_DB_PASSWORD = [System.Net.NetworkCredential]::new('', (Read-Host 'Пароль MySQL' -AsSecureString)).Password
$env:BLOG_SECRET_KEY = & .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
```

Переменные окружения передают настройки запущенным из этого окна программам. При открытии нового окна задай их заново. При смене `BLOG_SECRET_KEY` Flask перестанет принимать сессии, подписанные старым ключом.

## 3. Добавь тестового пользователя

```powershell
.\.venv\Scripts\python.exe -B .\Blog-App\db.py
```

Введи имя, например `alice`, затем дважды введи новый пароль для входа в **Blog-App**. Пароль MySQL из предыдущего шага нужен только для подключения Python к серверу. Скрипт скрывает ввод пароля Blog-App и записывает в таблицу его хеш. Для второго пользователя запусти команду ещё раз с другим именем.

## 4. Запусти Flask и проверь вход

```powershell
.\.venv\Scripts\python.exe -B -m flask --app Blog-App/app.py run
```

Открой `http://127.0.0.1:5000/` и войди с учётной записью, созданной в шаге 3. Проверь приветствие, затем отправь форму с неверным паролем и с именем, которого нет в таблице. В обоих случаях появится одно сообщение об ошибке. Браузер блокирует отправку пустых полей через `required`, а Flask повторяет проверку на сервере. В приватном окне без сессии прямой переход на `/login` возвращает на форму.

Для проверки недоступности базы останови Flask через `Ctrl+C`, временно задай `BLOG_DB_PORT` равным заведомо свободному локальному порту и запусти Flask снова. Отправка заполненной формы должна показать сообщение о недоступности базы. Затем верни рабочий порт и перезапусти Flask.
