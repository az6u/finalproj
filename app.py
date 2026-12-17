"""CPS 310 Recipe & Meal Planner starter application."""

from recipe_utils import (
    ALLOWED_TAGS,
    DAYS_OF_WEEK,
    add_meal_to_plan,
    add_recipe,
    add_tag_to_recipe,
    build_grocery_list,
    create_recipe,
    filter_by_category,
    filter_by_tag,
    find_recipe_by_name,
    format_quantity,
    get_tags,
    load_config,
    load_meal_plan,
    load_recipes,
    remove_meal_from_plan,
    remove_tag_from_recipe,
    save_meal_plan,
    save_recipes,
    search_by_name,
)


def ask_for_number(prompt):
    """Keep asking until the user types a valid number."""
    while True:
        answer = input(prompt).strip()
        try:
            return float(answer)
        except ValueError:
            print("Please enter a number.")


def add_recipe_from_input(recipes, recipe_file):
    """Ask the user for recipe details, then add and save the new recipe."""
    print("\nAdd a New Recipe")
    print("----------------")
    name = input("Recipe name: ")
    category = input("Category (Breakfast, Lunch, Dinner, Snack, ...): ")
    servings = int(ask_for_number("Servings: "))
    prep_time = int(ask_for_number("Prep time (minutes): "))
    cook_time = int(ask_for_number("Cook time (minutes): "))

    ingredients = []
    print("Enter ingredients. Leave the name blank when you are done.")
    while True:
        ingredient_name = input("  Ingredient name: ").strip()
        if ingredient_name == "":
            break
        quantity = ask_for_number("  Quantity: ")
        unit = input("  Unit (cup, lb, oz, ...): ").strip()
        ingredients.append({"name": ingredient_name, "quantity": quantity, "unit": unit})

    print(f"Dietary tags you can use: {', '.join(ALLOWED_TAGS)}")
    tag_text = input("Tags (separate with commas, or leave blank): ").strip()
    tags = []
    if tag_text != "":
        tags = tag_text.split(",")

    try:
        new_recipe = create_recipe(
            name, category, servings, prep_time, cook_time, ingredients, tags
        )
        add_recipe(recipes, new_recipe)
    except ValueError as error:
        print(f"Could not add recipe: {error}")
        return

    save_recipes(recipe_file, recipes)
    print(f"'{new_recipe['name']}' was added and saved!")


def display_recipe(recipe):
    """Display one recipe in a readable format."""
    print(f"\n{recipe['name']}")
    print("-" * len(recipe["name"]))
    print(f"Category: {recipe['category']}")
    print(f"Servings: {recipe['servings']}")
    print(f"Prep time: {recipe['prep_time']} minutes")
    print(f"Cook time: {recipe['cook_time']} minutes")
    tags = get_tags(recipe)
    if tags:
        print(f"Tags: {', '.join(tags)}")
    else:
        print("Tags: (none)")
    print("Ingredients:")
    for ingredient in recipe["ingredients"]:
        print(f"- {ingredient['quantity']} {ingredient['unit']} {ingredient['name']}")


def list_recipes(recipes):
    """Display a numbered list of recipe names."""
    if not recipes:
        print("\nNo recipes found.")
        return

    print("\nRecipes")
    print("-------")
    for index, recipe in enumerate(recipes, start=1):
        print(f"{index}. {recipe['name']} ({recipe['category']})")


def choose_recipe(recipes):
    """Prompt the user to select and view a recipe."""
    list_recipes(recipes)
    if not recipes:
        return

    try:
        selection = int(input("\nEnter recipe number: "))
    except ValueError:
        print("Invalid selection.")
        return

    if selection < 1 or selection > len(recipes):
        print("Invalid selection.")
        return

    display_recipe(recipes[selection - 1])


def filter_by_tag_from_input(recipes):
    """Ask for a dietary tag and list the recipes that have it."""
    print(f"\nDietary tags: {', '.join(ALLOWED_TAGS)}")
    tag = input("Enter tag: ")
    try:
        list_recipes(filter_by_tag(recipes, tag))
    except ValueError as error:
        print(error)


def edit_tags_from_input(recipes, recipe_file):
    """Ask for a recipe and add or remove one of its dietary tags, then save."""
    list_recipes(recipes)
    recipe_name = input("\nRecipe name: ")
    recipe = find_recipe_by_name(recipes, recipe_name)
    if recipe is None:
        print(f"No recipe named '{recipe_name.strip()}' was found.")
        return

    current_tags = get_tags(recipe)
    print(f"Current tags: {', '.join(current_tags) if current_tags else '(none)'}")
    print(f"Dietary tags: {', '.join(ALLOWED_TAGS)}")
    action = input("Type 'add' or 'remove': ").strip().lower()
    tag = input("Tag: ")

    try:
        if action == "add":
            add_tag_to_recipe(recipe, tag)
        elif action == "remove":
            remove_tag_from_recipe(recipe, tag)
        else:
            print("Please type 'add' or 'remove'.")
            return
    except ValueError as error:
        print(f"Could not change tags: {error}")
        return

    save_recipes(recipe_file, recipes)
    print(f"Tags for '{recipe['name']}' are now: {', '.join(get_tags(recipe)) or '(none)'}")


def show_meal_plan(meal_plan):
    """Print the meal plan, one day per line."""
    print("\nWeekly Meal Plan")
    print("----------------")
    for day in DAYS_OF_WEEK:
        meals = meal_plan[day]
        if meals:
            print(f"{day}: {', '.join(meals)}")
        else:
            print(f"{day}: (nothing planned)")


def add_meal_from_input(meal_plan, recipes, meal_plan_file):
    """Ask which recipe to add to which day, then save the plan."""
    list_recipes(recipes)
    recipe_name = input("\nRecipe name to add: ")
    day = input("Day of the week: ")
    try:
        add_meal_to_plan(meal_plan, day, recipe_name, recipes)
    except ValueError as error:
        print(f"Could not add meal: {error}")
        return
    save_meal_plan(meal_plan_file, meal_plan)
    print("Meal added to your plan!")


def remove_meal_from_input(meal_plan, meal_plan_file):
    """Ask which recipe to remove from which day, then save the plan."""
    show_meal_plan(meal_plan)
    day = input("\nDay of the week: ")
    recipe_name = input("Recipe name to remove: ")
    try:
        remove_meal_from_plan(meal_plan, day, recipe_name)
    except ValueError as error:
        print(f"Could not remove meal: {error}")
        return
    save_meal_plan(meal_plan_file, meal_plan)
    print("Meal removed from your plan.")


def show_grocery_list(meal_plan, recipes):
    """Print a combined shopping list for everything in the meal plan."""
    grocery_list = build_grocery_list(meal_plan, recipes)
    print("\nGrocery List")
    print("------------")
    if not grocery_list:
        print("Your meal plan is empty. Add some recipes to it first.")
        return
    for item in grocery_list:
        print(f"[ ] {format_quantity(item['quantity'])} {item['unit']} {item['name']}")


def main():
    """Run the starter Recipe & Meal Planner."""
    config = load_config("config.json")
    recipes = load_recipes(config["recipe_file"])
    meal_plan_file = config.get("meal_plan_file", "meal_plan.json")
    meal_plan = load_meal_plan(meal_plan_file)

    while True:
        print(f"\n{config['app_title']}")
        print("=" * len(config["app_title"]))
        print("1. List all recipes")
        print("2. Search recipes by name")
        print("3. Filter recipes by category")
        print("4. View recipe details")
        print("5. Add a new recipe")
        print("6. Filter recipes by dietary tag")
        print("7. Add or remove a dietary tag")
        print("8. View weekly meal plan")
        print("9. Add a recipe to the meal plan")
        print("10. Remove a recipe from the meal plan")
        print("11. Build grocery list from meal plan")
        print("12. Exit")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            list_recipes(recipes)
        elif choice == "2":
            term = input("Enter recipe name: ").strip()
            list_recipes(search_by_name(recipes, term))
        elif choice == "3":
            category = input("Enter category: ").strip()
            list_recipes(filter_by_category(recipes, category))
        elif choice == "4":
            choose_recipe(recipes)
        elif choice == "5":
            add_recipe_from_input(recipes, config["recipe_file"])
        elif choice == "6":
            filter_by_tag_from_input(recipes)
        elif choice == "7":
            edit_tags_from_input(recipes, config["recipe_file"])
        elif choice == "8":
            show_meal_plan(meal_plan)
        elif choice == "9":
            add_meal_from_input(meal_plan, recipes, meal_plan_file)
        elif choice == "10":
            remove_meal_from_input(meal_plan, meal_plan_file)
        elif choice == "11":
            show_grocery_list(meal_plan, recipes)
        elif choice == "12":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please choose 1-12.")


if __name__ == "__main__":
    main()
