# Farma Inc. — Quality Incident API

Локальний Flask REST API журналу інцидентів та HTTP-клієнт на `requests`.
Зовнішнє підключення до інтернету не потрібне: клієнт звертається до API через localhost.

## 1. Встановлення

```bash
python3 -m venv .venv
source .venv/bin/activate       # macOS/Linux
# .venv\Scripts\activate      # Windows
pip install -r requirements.txt
```

## 2. Запуск API

У першому терміналі:

```bash
python app.py
```

API буде доступний за адресою `http://127.0.0.1:5000`.

## 3. Перевірка клієнта

У другому терміналі, у тій самій папці та з активованим середовищем:

```bash
python client.py health
python client.py create
python client.py list
python client.py get 1
python client.py delete 1
```

## 4. Приклад запиту без CLI

```python
from client import IncidentAPIClient

client = IncidentAPIClient()
incident = client.create_incident({
    "title": "Затримка доставки",
    "description": "Замовлення прибуло із запізненням",
    "severity": "2,0",
    "location": "Склад № 1",
})
print(incident)
```

## 5. Перевірка тестів

```bash
pytest -v
```

## Правила API

- `POST /incidents` — створення інциденту; успіх: `201`, помилка введення: `400`.
- `GET /incidents` — список інцидентів.
- `GET /incidents/<id>` — один інцидент; якщо його немає: `404`.
- `DELETE /incidents/<id>` — видалення; якщо запису немає: `404`.
- `GET /health` — перевірка доступності API.

Нормалізація і правила валідації знаходяться в `core.py`, а не в інтерфейсі клієнта.
Дані зберігаються в пам'яті процесу, тому очищуються після перезапуску API.
