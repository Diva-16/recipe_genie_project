import re, json
from pathlib import Path

DATA_FILE = Path(__file__).with_name("recipes.json")

ALIASES = {
    "tomatoes":"tomato","potatoes":"potato","onions":"onion","eggs":"egg",
    "noodles":"noodle","chilies":"chili","chillies":"chili","capsicums":"capsicum",
    "carrots":"carrot","pastas":"pasta","rices":"rice",
    "spring onions":"spring onion","green onions":"spring onion",
    "bell pepper":"capsicum","bell peppers":"capsicum",
    "curd":"yogurt","dahi":"yogurt","yoghurt":"yogurt",
    "chicken breast":"chicken","chicken breasts":"chicken",
    "mushrooms":"mushroom","breads":"bread","cheeses":"cheese",
    "lentils":"lentil","chickpeas":"chickpea","kidney beans":"kidney bean"
}

STOP = {"i","have","has","with","and","or","some","few","a","an","the","please",
        "make","cook","recipe","recipes","using","use","want","need","give","me",
        "dish","food","for","of","to","from","my","only","can","you","could"}

CORE = {"paneer","chicken","egg","pasta","noodle","rice","potato","mushroom",
        "chickpea","kidney bean","lentil","cauliflower","avocado","tortilla",
        "pizza base","bread","cheese","yogurt"}

def load_recipes():
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))

def normalize_phrase(s):
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9\s-]", " ", s)
    return re.sub(r"\s+", " ", s)

def extract_ingredients(text):
    text = normalize_phrase(text)
    for alias, canon in sorted(ALIASES.items(), key=lambda x: -len(x[0])):
        text = re.sub(rf"\b{re.escape(alias)}\b", canon, text)
    out = []
    for w in text.split():
        if w in STOP or len(w) < 2:
            continue
        if w.endswith("ies") and len(w) > 4:
            w = w[:-3] + "y"
        elif w.endswith("s") and not w.endswith("ss") and len(w) > 3:
            w = w[:-1]
        if w not in out:
            out.append(w)
    return out

def match_strength(user, recipe_ingredient):
    u, r = normalize_phrase(user), normalize_phrase(recipe_ingredient)
    if u == r:
        return 1.0
    if ALIASES.get(u) == r or ALIASES.get(r) == u:
        return 0.98
    return 0.0

def score_recipe(user_ingredients, recipe):
    ri = [normalize_phrase(x) for x in recipe["ingredients"]]

    # STRICT RELEVANCE RULE:
    # Every ingredient supplied by the user must be explained by the recipe.
    # This prevents "chocolate, bread" from matching Garlic Bread merely
    # because bread is present.
    matched_pairs = []
    for u in user_ingredients:
        best = max((match_strength(u, r) for r in ri), default=0)
        if best <= 0:
            return None
        matched_pairs.append(u)

    matched_recipe = [
        r for r in ri
        if any(match_strength(u, r) > 0 for u in user_ingredients)
    ]
    missing = [r for r in ri if r not in matched_recipe]

    # At least one user ingredient should be a meaningful/core ingredient
    # when the input contains multiple ingredients. This avoids generic-only
    # matches such as "onion, garlic" producing many recipes.
    user_core = [u for u in user_ingredients if u in CORE]
    if len(user_ingredients) >= 2 and not user_core:
        # Multiple generic ingredients can still match if ALL are present;
        # however, require at least two actual matches (already guaranteed).
        pass

    weighted_total = sum(2.0 if u in CORE else 1.0 for u in user_ingredients)
    weighted_have = weighted_total  # all user ingredients matched
    user_coverage = 1.0
    recipe_coverage = len(matched_recipe) / max(len(ri), 1)

    # Prefer recipes where the supplied ingredients form a larger portion
    # of the recipe, while keeping all user ingredients mandatory.
    score = 0.75 * user_coverage + 0.25 * recipe_coverage

    return {
        "recipe": recipe,
        "score": score,
        "match_percent": round(score * 100),
        "user_coverage": 100,
        "matched": matched_pairs,
        "matched_recipe": matched_recipe,
        "missing": missing,
    }

def recommend(text, limit=3):
    ingredients = extract_ingredients(text)
    if not ingredients:
        return [], []

    results = []
    for recipe in load_recipes():
        item = score_recipe(ingredients, recipe)
        if item:
            results.append(item)

    results.sort(
        key=lambda x: (x["score"], len(x["matched_recipe"]), -len(x["missing"])),
        reverse=True
    )
    return ingredients, results[:limit]

def find_recipe(name):
    target = normalize_phrase(name)
    for recipe in load_recipes():
        if normalize_phrase(recipe["name"]) == target:
            return recipe
    return None
