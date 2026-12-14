from flask import Flask, abort, render_template

app = Flask(__name__)

CATALOG = {
    "otkrytka": {
        "name": "Открытка",
        "price": 35,
        "format": "A6 (105 × 148 мм)",
        "description": "Плотная матовая бумага 300 г/м², двусторонняя цветная печать.",
    },
    "plakat": {
        "name": "Плакат",
        "price": 180,
        "format": "A3 (297 × 420 мм)",
        "description": "Постерная бумага 170 г/м², яркая интерьерная печать.",
    },
    "nakleyka": {
        "name": "Наклейка",
        "price": 25,
        "format": "70 × 70 мм",
        "description": "Виниловая самоклеящаяся плёнка с контурной резкой.",
    },
}


@app.route("/")
def index():
    return render_template("index.html", catalog=CATALOG)


@app.route("/item/<code>")
def item_card(code: str):
    item = CATALOG.get(code)
    if item is None:
        abort(404)
    return render_template("card.html", code=code, item=item)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
