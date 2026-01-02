from flask import Flask, render_template, request, jsonify
import math
import re

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")


# ===== HELPER =====

def factorial(n):
    if n < 0:
        raise ValueError("Faktorial tidak valid")
    return math.factorial(n)


def check_parentheses(exp):
    return exp.count("(") == exp.count(")")


def has_empty_function(exp):
    return bool(re.search(r"(sin|cos|tan|log|ln)\(\)", exp))


def to_radian(x):
    return math.radians(x)


# ===== API =====

@app.route("/hitung", methods=["POST"])
def hitung():
    data = request.json
    exp = data.get("expression", "")

    if not exp:
        return jsonify({"error": "Input masih kosong"}), 400

    # VALIDASI
    if not check_parentheses(exp):
        return jsonify({"error": "Kurung tidak seimbang"}), 400

    if has_empty_function(exp):
        return jsonify({"error": "Fungsi trigonometri tidak boleh kosong"}), 400

    try:
        # normalisasi operator
        exp = exp.replace("×", "*").replace("÷", "/").replace("−", "-")

        # degree mode
        exp = re.sub(r"sin\(([^)]+)\)", r"math.sin(to_radian(\1))", exp)
        exp = re.sub(r"cos\(([^)]+)\)", r"math.cos(to_radian(\1))", exp)
        exp = re.sub(r"tan\(([^)]+)\)", r"math.tan(to_radian(\1))", exp)

        # logaritma & akar
        exp = exp.replace("log", "math.log10")
        exp = exp.replace("ln", "math.log")
        exp = exp.replace("√", "math.sqrt")

        # faktorial
        exp = re.sub(r"(\d+)\!", r"factorial(\1)", exp)

        allowed = {
            "math": math,
            "factorial": factorial,
            "to_radian": to_radian
        }

        result = eval(exp, {"__builtins__": None}, allowed)
        return jsonify({"result": round(result, 6)})

    except ZeroDivisionError:
        return jsonify({"error": "Tidak bisa dibagi 0"}), 400

    except Exception:
        return jsonify({"error": "Perhitungan tidak valid"}), 400


if __name__ == "__main__":
    app.run(debug=True)
