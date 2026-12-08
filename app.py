"""SafePlate backend (Flask). Run with: python app.py  ->  http://127.0.0.1:5000"""
from flask import Flask, jsonify, render_template, request
from engine import analyze, load_kb

app = Flask(__name__)
KB = load_kb()


def all_known_ingredients(kb):
    known = set(kb["allergens_of"]) | set(kb["parts"]) | set(kb["may_contain"]) | set(kb["substitutes"])
    for parts in kb["parts"].values():
        known.update(parts)
    for ings in kb["dishes"].values():
        known.update(ings)
    return known


KNOWN = all_known_ingredients(KB)


@app.route("/")
def home():
    return render_template("index.html", allergens=KB["allergens"], dishes=sorted(KB["dishes"]))


@app.route("/api/check", methods=["POST"])
def check():
    data = request.get_json(force=True)
    allergies = [a for a in data.get("allergies", []) if a in KB["allergens"]]
    if not allergies:
        return jsonify(error="Please select at least one allergy."), 400

    dish, unknown = data.get("dish"), []
    if dish:
        if dish not in KB["dishes"]:
            return jsonify(error="Unknown dish."), 400
        result = analyze(KB, allergies, dish=dish)
    else:
        ingredients = [x.strip().lower().replace(" ", "_") for x in data.get("ingredients", "").split(",") if x.strip()]
        if not ingredients:
            return jsonify(error="Choose a dish or type some ingredients."), 400
        unknown = [i for i in ingredients if i not in KNOWN]
        result = analyze(KB, allergies, ingredients=ingredients)
        if unknown and result["verdict"] == "SAFE":
            result["verdict"] = "UNVERIFIED"   # we can't vouch for ingredients we don't know
    result["unknown"] = unknown
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
