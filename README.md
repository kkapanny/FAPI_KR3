# Контрольная работа №3 (FastAPI)

Решения выполнены по заданиям из КР3. Для каждого задания сделан отдельный файл:

- `task6_1.py`
- `task6_2.py`
- `task6_3.py`
- `task6_4.py`
- `task6_5.py`
- `task7_1.py`
- `task8_1/` (`database.py`, `create_users_table.py`, `main.py`)
- `task8_2.py`

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Запуск

Запуск любого задания:

```bash
fastapi dev task6_1.py
```

Замените `task6_1.py` на нужный файл (`task6_2.py`, `task6_3.py`, ...).

## Пример тестирования через curl

### task6_1

```bash
curl -u user1:pass1 http://127.0.0.1:8000/login
curl -u user1:wrongpass http://127.0.0.1:8000/login
```

### task6_2

```bash
curl -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","password":"correctpass"}'

curl -u user1:correctpass http://127.0.0.1:8000/login
curl -u user1:wrongpass http://127.0.0.1:8000/login
```

### task6_4

```bash
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"john_doe","password":"securepassword123"}'
```

Затем подставьте `access_token`:

```bash
curl http://127.0.0.1:8000/protected_resource \
  -H "Authorization: Bearer <TOKEN>"
```

### task8_1

Сначала создать таблицу (один раз):

```bash
cd task8_1
python create_users_table.py
```

Потом запустить API:

```bash
fastapi dev main.py
```

И отправить запрос:

```bash
curl -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user","password":"12345"}'
```

### task8_2

```bash
curl -X POST http://127.0.0.1:8000/todos \
  -H "Content-Type: application/json" \
  -d '{"title":"Buy groceries","description":"Milk, eggs, bread"}'
```
