from flask import Flask, render_template, request, redirect, url_for, session
from recipe_engine import recommend, find_recipe, load_recipes

app = Flask(__name__)
app.secret_key = "recipegenie-college-project-secret-key"

@app.route("/")
def home():
    return render_template("index.html", recipes=load_recipes()[:6])

@app.route("/finder", methods=["GET", "POST"])
def finder():
    query = ""
    ingredients = []
    results = []
    searched = False
    if request.method == "POST":
        query = request.form.get("ingredients", "").strip()
        ingredients, results = recommend(query, limit=3)
        searched = True
    return render_template("finder.html", query=query, ingredients=ingredients,
                           results=results, searched=searched)

@app.route("/recipe/<path:name>")
def recipe_details(name):
    recipe = find_recipe(name)
    if not recipe:
        return "Recipe not found", 404
    return render_template("details.html", recipe=recipe)

@app.route("/favorite/<path:name>", methods=["POST"])
def favorite(name):
    favorites = session.get("favorites", [])
    if name in favorites:
        favorites.remove(name)
    else:
        favorites.append(name)
    session["favorites"] = favorites
    return redirect(request.referrer or url_for("finder"))

@app.route("/favorites")
def favorites():
    names = session.get("favorites", [])
    recipes = [r for r in load_recipes() if r["name"] in names]
    return render_template("favorites.html", recipes=recipes)

if __name__ == "__main__":
    app.run(debug=True)
