# RecipeGenie — Flask Edition

## Stack
Python + Flask + HTML/Jinja2 + CSS + JSON.

## Run on Windows

```powershell
cd "RecipeGenie_Flask"
C:\Python314\python.exe -m pip install -r requirements.txt
C:\Python314\python.exe app.py
```

Open `http://127.0.0.1:5000`.

## Relevance-first recommendation
The recommender is deliberately strict:
- normalizes common singular/plural and alias forms;
- exact ingredient matching is used instead of loose word overlap;
- distinctive ingredients such as paneer, chicken, egg, pasta, noodle, rice and potato receive higher weight;
- **every ingredient typed by the user is mandatory** for a recipe to qualify;
- if even one typed ingredient is missing, that recipe is rejected;
- this prevents false matches such as `chocolate, bread` → `Garlic Bread`;
- only the top 3 recipes that contain **all** supplied ingredients are displayed.

This prevents unrelated results caused by common ingredients such as onion, tomato or garlic.

## Structure

```text
RecipeGenie_Flask/
├── app.py
├── recipe_engine.py
├── recipes.json
├── requirements.txt
├── README.md
├── static/
│   └── style.css
└── templates/
    ├── base.html
    ├── index.html
    ├── finder.html
    ├── details.html
    └── favorites.html
```
