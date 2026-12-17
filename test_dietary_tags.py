"""Tests for the Dietary Tags feature."""

import pytest

from recipe_utils import (
    add_tag_to_recipe,
    clean_tag,
    create_recipe,
    filter_by_tag,
    get_tags,
    load_recipes,
    remove_tag_from_recipe,
)


def make_recipes():
    return [
        {"name": "Veggie Omelet", "category": "Breakfast", "tags": ["vegetarian", "gluten-free"]},
        {"name": "Chicken Alfredo", "category": "Dinner", "tags": ["high-protein"]},
        {"name": "Plain Toast", "category": "Breakfast"},
    ]


def test_clean_tag_ignores_case_and_spaces():
    assert clean_tag("  VeGaN ") == "vegan"


def test_clean_tag_rejects_unknown_tag():
    with pytest.raises(ValueError):
        clean_tag("keto")


def test_get_tags_returns_empty_list_when_recipe_has_no_tags():
    assert get_tags({"name": "Plain Toast"}) == []


def test_add_tag_to_recipe_adds_tag():
    recipe = {"name": "Plain Toast"}
    add_tag_to_recipe(recipe, "Vegetarian")
    assert recipe["tags"] == ["vegetarian"]


def test_add_tag_to_recipe_rejects_duplicate_tag():
    recipe = {"name": "Veggie Omelet", "tags": ["vegetarian"]}
    with pytest.raises(ValueError):
        add_tag_to_recipe(recipe, "vegetarian")


def test_add_tag_to_recipe_rejects_invalid_tag():
    recipe = {"name": "Plain Toast"}
    with pytest.raises(ValueError):
        add_tag_to_recipe(recipe, "tasty")


def test_remove_tag_from_recipe_removes_tag():
    recipe = {"name": "Veggie Omelet", "tags": ["vegetarian", "gluten-free"]}
    remove_tag_from_recipe(recipe, "gluten-free")
    assert recipe["tags"] == ["vegetarian"]


def test_remove_tag_from_recipe_rejects_missing_tag():
    recipe = {"name": "Veggie Omelet", "tags": ["vegetarian"]}
    with pytest.raises(ValueError):
        remove_tag_from_recipe(recipe, "vegan")


def test_filter_by_tag_returns_matching_recipes():
    result = filter_by_tag(make_recipes(), "vegetarian")
    assert [recipe["name"] for recipe in result] == ["Veggie Omelet"]


def test_filter_by_tag_handles_recipes_without_tags():
    result = filter_by_tag(make_recipes(), "high-protein")
    assert [recipe["name"] for recipe in result] == ["Chicken Alfredo"]


def test_filter_by_tag_returns_empty_list_when_no_match():
    assert filter_by_tag(make_recipes(), "vegan") == []


def test_filter_by_tag_rejects_invalid_tag():
    with pytest.raises(ValueError):
        filter_by_tag(make_recipes(), "spicy")


def test_create_recipe_saves_clean_tags_without_duplicates():
    ingredients = [{"name": "eggs", "quantity": 2, "unit": "whole"}]
    recipe = create_recipe(
        "Eggs", "Breakfast", 1, 2, 5, ingredients, [" Vegetarian", "vegetarian", "GLUTEN-FREE"]
    )
    assert recipe["tags"] == ["vegetarian", "gluten-free"]


def test_create_recipe_rejects_invalid_tag():
    ingredients = [{"name": "eggs", "quantity": 2, "unit": "whole"}]
    with pytest.raises(ValueError):
        create_recipe("Eggs", "Breakfast", 1, 2, 5, ingredients, ["yummy"])


def test_every_recipe_in_data_file_uses_allowed_tags():
    for recipe in load_recipes("recipes.json"):
        for tag in get_tags(recipe):
            assert clean_tag(tag) == tag
