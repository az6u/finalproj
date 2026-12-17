"""Utility functions for the Recipe & Meal Planner."""

import json


def load_config(filename):
    """Load application configuration from a JSON file."""
    with open(filename, encoding="utf-8") as file:
        return json.load(file)


def load_recipes(filename):
    """Load recipe data from a JSON file."""
    with open(filename, encoding="utf-8") as file:
        return json.load(file)


def search_by_name(recipes, search_term):
    """Return recipes whose names contain the search term."""
    search_term = search_term.lower()
    return [
        recipe
        for recipe in recipes
        if search_term in recipe["name"].lower()
    ]


def filter_by_category(recipes, category):
    """Return recipes that match the requested category."""
    category = category.lower()
    return [
        recipe
        for recipe in recipes
        if recipe["category"].lower() == category
    ]


def create_recipe(name, category, servings, prep_time, cook_time, ingredients, tags=None):
    """Build a new recipe dictionary after checking that the values make sense.

    Raises ValueError with a helpful message if something is wrong.
    """
    name = name.strip()
    category = category.strip()

    if name == "":
        raise ValueError("Recipe name cannot be blank.")
    if category == "":
        raise ValueError("Category cannot be blank.")
    if servings <= 0:
        raise ValueError("Servings must be greater than 0.")
    if prep_time < 0 or cook_time < 0:
        raise ValueError("Prep time and cook time cannot be negative.")
    if len(ingredients) == 0:
        raise ValueError("A recipe needs at least one ingredient.")

    for ingredient in ingredients:
        if ingredient["name"].strip() == "":
            raise ValueError("Ingredient name cannot be blank.")
        if ingredient["quantity"] <= 0:
            raise ValueError("Ingredient quantity must be greater than 0.")

    clean_tags = []
    if tags is not None:
        for tag in tags:
            tag = clean_tag(tag)
            if tag not in clean_tags:
                clean_tags.append(tag)

    return {
        "name": name,
        "category": category,
        "servings": servings,
        "prep_time": prep_time,
        "cook_time": cook_time,
        "ingredients": ingredients,
        "tags": clean_tags,
    }


def add_recipe(recipes, new_recipe):
    """Add a recipe to the list unless one with the same name already exists."""
    for recipe in recipes:
        if recipe["name"].lower() == new_recipe["name"].lower():
            raise ValueError(f"A recipe named '{new_recipe['name']}' already exists.")
    recipes.append(new_recipe)
    return recipes


def save_recipes(filename, recipes):
    """Save the list of recipes to a JSON file."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(recipes, file, indent=2)


# ---------------------------------------------------------------------------
# Feature 2: Weekly meal plan
# ---------------------------------------------------------------------------

DAYS_OF_WEEK = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def create_empty_meal_plan():
    """Return a meal plan with an empty list of recipe names for each day."""
    meal_plan = {}
    for day in DAYS_OF_WEEK:
        meal_plan[day] = []
    return meal_plan


def find_day(day):
    """Turn user input like 'monday' or ' MON ' into 'Monday'.

    Raises ValueError if the input is not a day of the week.
    """
    day = day.strip().lower()
    for real_day in DAYS_OF_WEEK:
        if real_day.lower() == day or real_day.lower()[:3] == day:
            return real_day
    raise ValueError(f"'{day}' is not a day of the week.")


def find_recipe_by_name(recipes, name):
    """Return the recipe with this exact name (ignoring case), or None."""
    name = name.strip().lower()
    for recipe in recipes:
        if recipe["name"].lower() == name:
            return recipe
    return None


def add_meal_to_plan(meal_plan, day, recipe_name, recipes):
    """Add a recipe to a day of the meal plan.

    Raises ValueError if the day or recipe is not valid.
    """
    real_day = find_day(day)
    recipe = find_recipe_by_name(recipes, recipe_name)
    if recipe is None:
        raise ValueError(f"No recipe named '{recipe_name.strip()}' was found.")
    meal_plan[real_day].append(recipe["name"])
    return meal_plan


def remove_meal_from_plan(meal_plan, day, recipe_name):
    """Remove a recipe from a day of the meal plan.

    Raises ValueError if the recipe is not planned for that day.
    """
    real_day = find_day(day)
    for planned_name in meal_plan[real_day]:
        if planned_name.lower() == recipe_name.strip().lower():
            meal_plan[real_day].remove(planned_name)
            return meal_plan
    raise ValueError(f"'{recipe_name.strip()}' is not planned for {real_day}.")


def load_meal_plan(filename):
    """Load the meal plan from a JSON file, or start a new one if the file is missing."""
    meal_plan = create_empty_meal_plan()
    try:
        with open(filename, encoding="utf-8") as file:
            saved_plan = json.load(file)
    except FileNotFoundError:
        return meal_plan

    # Only keep real days, so a broken file cannot add strange keys.
    for day in DAYS_OF_WEEK:
        if day in saved_plan:
            meal_plan[day] = saved_plan[day]
    return meal_plan


def save_meal_plan(filename, meal_plan):
    """Save the meal plan to a JSON file."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(meal_plan, file, indent=2)


# ---------------------------------------------------------------------------
# Feature: Dietary tags
# ---------------------------------------------------------------------------

ALLOWED_TAGS = [
    "vegetarian",
    "vegan",
    "gluten-free",
    "dairy-free",
    "high-protein",
]


def clean_tag(tag):
    """Turn user input like ' Vegan ' into 'vegan' and make sure it is allowed.

    Raises ValueError if the tag is not in ALLOWED_TAGS.
    """
    tag = tag.strip().lower()
    if tag not in ALLOWED_TAGS:
        raise ValueError(
            f"'{tag}' is not a valid tag. Choose from: {', '.join(ALLOWED_TAGS)}."
        )
    return tag


def get_tags(recipe):
    """Return the recipe's list of tags (an empty list if it has none)."""
    return recipe.get("tags", [])


def add_tag_to_recipe(recipe, tag):
    """Add a dietary tag to a recipe. Raises ValueError if the tag is invalid or already there."""
    tag = clean_tag(tag)
    tags = get_tags(recipe)
    if tag in tags:
        raise ValueError(f"'{recipe['name']}' is already tagged '{tag}'.")
    tags.append(tag)
    recipe["tags"] = tags
    return recipe


def remove_tag_from_recipe(recipe, tag):
    """Remove a dietary tag from a recipe. Raises ValueError if the recipe does not have it."""
    tag = clean_tag(tag)
    tags = get_tags(recipe)
    if tag not in tags:
        raise ValueError(f"'{recipe['name']}' is not tagged '{tag}'.")
    tags.remove(tag)
    recipe["tags"] = tags
    return recipe


def filter_by_tag(recipes, tag):
    """Return the recipes that have the given dietary tag."""
    tag = clean_tag(tag)
    return [recipe for recipe in recipes if tag in get_tags(recipe)]


# ---------------------------------------------------------------------------
# Feature: Grocery list from the meal plan
# ---------------------------------------------------------------------------


def build_grocery_list(meal_plan, recipes):
    """Combine the ingredients of every recipe in the meal plan into one list.

    Ingredients with the same name and unit are added together, so two
    recipes that each need 1 cup of rice become 2 cups of rice.
    Returns a list of {"name", "quantity", "unit"} dictionaries sorted by name.
    """
    totals = {}
    for day in DAYS_OF_WEEK:
        for recipe_name in meal_plan.get(day, []):
            recipe = find_recipe_by_name(recipes, recipe_name)
            if recipe is None:
                continue  # the recipe was removed, so skip it
            for ingredient in recipe["ingredients"]:
                key = (ingredient["name"].lower(), ingredient["unit"].lower())
                if key in totals:
                    totals[key] += ingredient["quantity"]
                else:
                    totals[key] = ingredient["quantity"]

    grocery_list = []
    for (name, unit), quantity in sorted(totals.items()):
        grocery_list.append({"name": name, "quantity": quantity, "unit": unit})
    return grocery_list


def format_quantity(quantity):
    """Show 2.0 as '2' and 1.25 as '1.25' so the list is easy to read."""
    quantity = round(quantity, 2)
    if quantity == int(quantity):
        return str(int(quantity))
    return str(quantity)
