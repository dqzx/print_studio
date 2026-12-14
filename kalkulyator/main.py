from html import escape

from fastapi import FastAPI, Form, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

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
            detail="Количество должно быть целым числом начиная с 1.",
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
            f'<option value="{code}"{selected}>{escape(data["name"])} — {data["price"]} ₽/шт.</option>'
        )
    options_html = "\n".join(options)

    feedback_html = ""
    if error:
        feedback_html = f'<div class="alert error">{escape(error)}</div>'
    elif result:
        item_name = CATALOG[result.item]["name"]
        feedback_html = (
            f'<div class="alert ok">'
            f'<div><span>Изделие</span><strong>{escape(item_name)}</strong></div>'
            f'<div><span>Тираж</span><strong>{result.quantity} шт.</strong></div>'
            f'<div class="sum"><span>Итого</span><strong>{result.total} ₽</strong></div>'
            f'</div>'
        )

    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Калькулятор — Студия печати «Оттиск»</title>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: system-ui, -apple-system, sans-serif;
      background: #f5f7fa;
      color: #1f2937;
      line-height: 1.5;
    }}
    .wrap {{ max-width: 480px; margin: 48px auto; padding: 0 20px; }}
    .brand {{ margin: 0 0 20px; font-size: 15px; color: #6b7280; font-weight: 600; }}
    .card {{
      background: #fff;
      border: 1px solid #e5e7eb;
      border-radius: 12px;
      padding: 28px;
      box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
    }}
    h1 {{ margin: 0 0 18px; font-size: 24px; }}
    label {{ display: block; margin: 14px 0 6px; font-size: 14px; font-weight: 600; }}
    select, input, button {{
      width: 100%;
      padding: 10px 12px;
      font-size: 16px;
      border-radius: 8px;
      border: 1px solid #d1d5db;
    }}
    select:focus, input:focus {{ outline: 2px solid #93c5fd; border-color: #2563eb; }}
    button {{
      margin-top: 20px;
      background: #2563eb;
      color: #fff;
      border: none;
      font-weight: 600;
      cursor: pointer;
    }}
    button:hover {{ background: #1d4ed8; }}
    .alert {{
      margin-top: 20px;
      padding: 14px 16px;
      border-radius: 10px;
      font-size: 15px;
    }}
    .alert.error {{
      background: #fef2f2;
      border: 1px solid #fecaca;
      color: #b91c1c;
    }}
    .alert.ok {{
      background: #f0fdf4;
      border: 1px solid #bbf7d0;
    }}
    .alert.ok div {{
      display: flex;
      justify-content: space-between;
      padding: 4px 0;
    }}
    .alert.ok .sum {{
      border-top: 1px solid #bbf7d0;
      margin-top: 6px;
      padding-top: 8px;
      font-size: 18px;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <p class="brand">Студия печати «Оттиск»</p>
    <main class="card">
      <h1>Калькулятор тиража</h1>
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
    </main>
  </div>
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
