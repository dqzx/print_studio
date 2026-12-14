# Студия печати «Оттиск» (`print_studio`)

Учебный проект из двух приложений: витрины на Flask и калькулятора тиража на FastAPI.

## Тема и правило расчёта

Стоимость заказа считается по формуле: `итого = цена за экземпляр × тираж` (целое число от `1`).

Каталог:
- `otkrytka` — Открытка (A6), `35 ₽`
- `plakat` — Плакат (A3), `180 ₽`
- `nakleyka` — Наклейка (70 × 70 мм), `25 ₽`

Пример расчёта: 4 открытки по `35 ₽` стоят `140 ₽`.

## Запуск каждого приложения отдельно

### Витрина (Flask)
```bash
cd vitrina
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

### Калькулятор (FastAPI)
```bash
cd kalkulyator
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Запуск через Docker Compose

```bash
docker compose up --build
```

Если на сервере выданы отдельные порты:
```bash
VITRINA_PORT=ПОРТ_1 KALKULYATOR_PORT=ПОРТ_2 docker compose up --build -d
```

## Адреса

- Витрина: `http://localhost:5000/`
- Форма калькулятора: `http://localhost:8000/`
- Документация API (`/docs`): `http://localhost:8000/docs`
