from html import escape

from fastapi import FastAPI, Form, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Калькулятор студии печати")

CATALOG = {
    "otkrytka": {"name": "Открытка", "price": 35},
    "plakat": {"name": "Плакат", "price": 180},
    "nakleyka": {"name": "Наклейка", "price": 25},
}


class CalcResponse(BaseModel):
    item: str
    quantity: int
    total: int


def calculate_order(item: str, quantity: int) -> CalcResponse:
    if item not in CATALOG:
        raise HTTPException(
            status_code=422,
            detail=f"Неизвестный код изделия '{item}'. Доступные коды: {', '.join(CATALOG)}.",
        )
    if quantity < 1:
        raise HTTPException(
            status_code=422,
            detail="Поле quantity должно быть целым числом не меньше 1.",
        )
    total = CATALOG[item]["price"] * quantity
    return CalcResponse(item=item, quantity=quantity, total=total)


@app.get("/api/calc", response_model=CalcResponse)
def api_calc(
    item: str = Query(..., description="Код изделия (например, otkrytka)"),
    quantity: int = Query(..., ge=1, description="Тираж: целое число от 1"),
):
    return calculate_order(item, quantity)


def render_form_page(
    selected_item: str = "otkrytka",
    quantity_value: str = "1",
    result: CalcResponse | None = None,
    error: str | None = None,
) -> str:
    options = []
    for code, data in CATALOG.items():
        selected = " selected" if code == selected_item else ""
        options.append(
            f'<option value="{code}"{selected}>{escape(data["name"])} ({data["price"]} ₽/шт.)</option>'
        )
    options_html = "\n".join(options)

    feedback_html = ""
    if error:
        feedback_html = f'<p style="color:#b91c1c;"><strong>Ошибка:</strong> {escape(error)}</p>'
    elif result:
        item_name = CATALOG[result.item]["name"]
        feedback_html = (
            f'<div style="border:1px solid #16a34a;padding:12px;border-radius:8px;margin-top:16px;">'
            f'<p><strong>Изделие:</strong> {escape(item_name)} (<code>{result.item}</code>)</p>'
            f'<p><strong>Тираж:</strong> {result.quantity}</p>'
            f'<p><strong>Сумма:</strong> {result.total} ₽</p>'
            f'</div>'
        )

    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Калькулятор — Студия печати</title>
  <style>
    body {{ font-family: sans-serif; max-width: 560px; margin: 32px auto; padding: 0 16px; }}
    label {{ display: block; margin-top: 12px; font-weight: 600; }}
    select, input, button {{ margin-top: 6px; padding: 8px; font-size: 16px; width: 100%; box-sizing: border-box; }}
    button {{ margin-top: 16px; cursor: pointer; }}
  </style>
</head>
<body>
  <h1>Студия печати «Оттиск» — калькулятор</h1>
  <form method="post" action="/">
    <label for="item">Изделие</label>
    <select id="item" name="item">
      {options_html}
    </select>

    <label for="quantity">Тираж (целое число от 1)</label>
    <input id="quantity" name="quantity" type="number" step="1" value="{escape(quantity_value)}" required>

    <button type="submit">Рассчитать</button>
  </form>
  {feedback_html}
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def form_get():
    return render_form_page()


@app.post("/", response_class=HTMLResponse)
def form_post(item: str = Form(...), quantity: str = Form(...)):
    try:
        qty = int(quantity)
    except ValueError:
        return HTMLResponse(
            render_form_page(
                selected_item=item,
                quantity_value=quantity,
                error="Введите целое число экземпляров начиная с 1.",
            ),
            status_code=422,
        )

    try:
        calc = calculate_order(item, qty)
    except HTTPException as exc:
        return HTMLResponse(
            render_form_page(
                selected_item=item,
                quantity_value=quantity,
                error=str(exc.detail),
            ),
            status_code=exc.status_code,
        )

    return render_form_page(selected_item=item, quantity_value=str(qty), result=calc)
