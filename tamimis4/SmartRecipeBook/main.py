from cookbook import Cookbook
from models import Ingredient, MealRecipe, DessertRecipe, ValidationError
from ai_assistant import ask_assistant

def show_menu():
    print("\n--- Smart Recipe Book ---")
    print("1. List recipes")
    print("2. Search recipes")
    print("3. Add recipe")
    print("4. Remove recipe")
    print("5. Scale recipe")
    print("6. Recommend recipes")
    print("7. Ask AI assistant")
    print("8. Exit")


def show_recipe(recipe):
    print(recipe.display())
    print(f"Servings: {recipe.servings}")
    print(f"Difficulty: {recipe.difficulty}")
    print("\nIngredients")
    for i in recipe.ingredients:
        print(f"- {i.quantity} {i.unit} {i.name}")
    print("\nSteps:")
    for number, step in enumerate(recipe.steps, 1):
        print(f"{number}. {step}")

def create_recipe():
    recipe_id = input("Recipe ID: ").strip()
    name = input("Recipe name: ").strip()
    minutes = int(input("Cooking time:"))
    servings = int(input("Servings: "))
    difficulty = input("Difficulty: ").lower().strip()
    ingredients = []
    count = int(input("Number of ingredients: "))
    for i in range(count):
        ingredient_name = input("Ingredient name: ")
        quantity = float(input("Quantity: "))
        unit = input("Unit: ")
        ingredients.append(Ingredient(ingredient_name, quantity, unit))
    steps = []
    count = int(input("Number of steps: "))
    for i in range(count):
        steps.append(input("Enter step: "))
    category = input("Meal or dessert: ").lower().strip()
    args = (recipe_id, name, ingredients, steps,
            minutes, servings, difficulty)
    if category == "dessert":
        chilled = input("Chilled? (yes/no): ").lower() == "yes"
        return DessertRecipe(*args, chilled=chilled)
    meal_type = input("Meal type: ")
    return MealRecipe(*args, meal_type=meal_type)

def main(): 
    book = Cookbook("recipes.json")
    book.load()

    while True: 
        show_menu()
        choice = input("Choose an option: ")

        try: 
            if choice == "1":
                for recipe in book.list_recipes():
                    show_recipe(recipe)
            elif choice == "2":
                keyword = input("Search: ")
                for recipe in book.search_recipes(keyword):
                    show_recipe(recipe)

            elif choice == "3":
                recipe = create_recipe()
                book.add_recipe(recipe)
                print("Recipe added successfully.")

            elif choice == "4":
                recipe_id = input("Recipe ID: ")
                book.remove_recipe(recipe_id)
                print("Recipe removed successfully.")

            elif choice == "5":
                recipe_id = input("Recipe ID: ")
                recipe = book.find_recipe(recipe_id)
                if recipe is None:
                    print("Recipe not found.")
                else: 
                    servings = int(input("New servings: "))
                    for i in recipe.scale(servings):
                        print(f"{i.quantity} {i.unit} {i.name}")

            elif choice == "6":
                available = input("Available ingredients: ").lower().split(",")
                available = [i.strip() for i in available]
                for recipe in book.recommend_recipes(available):
                    print(recipe.display())

            elif choice == "7":
                question = input("Ask a question: ")
                print(ask_assistant(question, book.recipes))

            elif choice == "8":
                print("Goodbye!")
                break 
            else: 
                print("Invalid option.")
        except(ValidationError, ValueError) as exc:
            print(f"Error: {exc}")

if __name__ == "__main__":
    main()
