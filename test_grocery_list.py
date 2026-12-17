"""Tests for the Grocery List feature."""

from recipe_utils import build_grocery_list, create_empty_meal_plan, format_quantity

RECIPES = [
    {
        "name": "Taco Bowl",
        "ingredients": [
            {"name": "rice", "quantity": 2, "unit": "cups"},
            {"name": "black beans", "quantity": 1, "unit": "can"},
        ],
    },
    {
        "name": "Rice Pudding",
        "ingredients": [
            {"name": "Rice", "quantity": 0.5, "unit": "cups"},
            {"name": "milk", "quantity": 2, "unit": "cups"},
        ],
    },
]


def test_empty_meal_plan_gives_empty_grocery_list():
    assert build_grocery_list(create_empty_meal_plan(), RECIPES) == []


def test_grocery_list_lists_ingredients_of_one_recipe():
    meal_plan = create_empty_meal_plan()
    meal_plan["Monday"] = ["Taco Bowl"]
    assert build_grocery_list(meal_plan, RECIPES) == [
        {"name": "black beans", "quantity": 1, "unit": "can"},
        {"name": "rice", "quantity": 2, "unit": "cups"},
    ]


def test_grocery_list_adds_up_same_ingredient_from_different_recipes():
    meal_plan = create_empty_meal_plan()
    meal_plan["Monday"] = ["Taco Bowl"]
    meal_plan["Friday"] = ["Rice Pudding"]
    result = build_grocery_list(meal_plan, RECIPES)
    rice = [item for item in result if item["name"] == "rice"][0]
    assert rice["quantity"] == 2.5


def test_grocery_list_counts_a_recipe_planned_twice():
    meal_plan = create_empty_meal_plan()
    meal_plan["Monday"] = ["Taco Bowl"]
    meal_plan["Tuesday"] = ["Taco Bowl"]
    result = build_grocery_list(meal_plan, RECIPES)
    beans = [item for item in result if item["name"] == "black beans"][0]
    assert beans["quantity"] == 2


def test_grocery_list_keeps_different_units_separate():
    recipes = [
        {"name": "A", "ingredients": [{"name": "milk", "quantity": 1, "unit": "cup"}]},
        {"name": "B", "ingredients": [{"name": "milk", "quantity": 1, "unit": "gallon"}]},
    ]
    meal_plan = create_empty_meal_plan()
    meal_plan["Monday"] = ["A", "B"]
    assert len(build_grocery_list(meal_plan, recipes)) == 2


def test_grocery_list_skips_recipes_that_no_longer_exist():
    meal_plan = create_empty_meal_plan()
    meal_plan["Monday"] = ["Deleted Recipe", "Taco Bowl"]
    assert len(build_grocery_list(meal_plan, RECIPES)) == 2


def test_grocery_list_is_sorted_by_name():
    meal_plan = create_empty_meal_plan()
    meal_plan["Monday"] = ["Rice Pudding", "Taco Bowl"]
    names = [item["name"] for item in build_grocery_list(meal_plan, RECIPES)]
    assert names == sorted(names)


def test_format_quantity_drops_zero_decimals():
    assert format_quantity(2.0) == "2"


def test_format_quantity_keeps_real_decimals():
    assert format_quantity(1.25) == "1.25"


def test_format_quantity_rounds_long_decimals():
    assert format_quantity(0.1 + 0.2) == "0.3"
