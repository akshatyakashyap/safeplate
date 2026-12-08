# SafePlate

**Rule-based AI that explains why your meal is safe.**

SafePlate is a food allergy and meal safety advisor built as a symbolic AI project. Pick your allergies and a dish (or type your own ingredients) and it answers **Safe**, **Risky**, **Unsafe** or **Unverified**, shows the chain of reasoning behind the verdict, and suggests safer swaps.

There is no machine learning and no training data. A hand-written knowledge base of facts is combined with if-then rules and a forward-chaining inference engine.

## How it works

1. **Expand:** if a meal contains X and X is made with Y, the meal contains Y (repeated until nothing new appears).
2. **Allergens:** if X carries allergen A, the meal has A.
3. **Traces:** if X may contain A, the meal may have A.
4. **Unsafe:** the meal has an allergen the user is allergic to.
5. **Risky:** only traces match the user's allergies.
6. **Swaps:** suggest substitutes that trigger none of the user's allergies.

Typed ingredients that are not in the knowledge base are flagged, and a meal with no match but unknown ingredients is marked **Unverified** instead of Safe.

Example: for a soy allergy and Pad Thai, the explanation is *soy sauce is in the meal, soy sauce is made with soy bean, soy bean contains soy*.

## Project structure

```
safeplate/
    app.py                 Flask backend (routes and validation)
    engine.py              Inference engine (forward chaining and explanations)
    knowledge_base.json    Allergens, ingredient parts, traces, swaps, dishes
    requirements.txt       Dependencies (Flask)
    static/                Optional salad.jpg for the left panel
    templates/index.html   Frontend page
```

## Run it

```
python3 -m pip install -r requirements.txt
python3 app.py
```

Open the address printed in the terminal (usually `http://127.0.0.1:5000`). On macOS, if port 5000 is busy (AirPlay Receiver), change the last line of `app.py` to `app.run(debug=True, port=5001)`.

Run `python3 engine.py` to see demo results without the website. After editing `knowledge_base.json`, restart the server.

## Limitations

The knowledge base is hand-written and limited, recipes are fixed, and severity and quantity are not modelled. SafePlate is a college project and **not medical advice**. Always check food labels.
