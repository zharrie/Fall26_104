class ValidationError(Exception):
    pass
class Ingredient: 
    allowed_units = ["cup", "tbsp", "tsp", "g", "kg",
                        "ml", "l", "piece", "pinch"]
    def __init__(self, name, quantity,unit):
        if not name.strip():
            raise ValidationError("Ingredient name cannot be empty.")
        if quantity <= 0:
            raise ValidationError("Quantity must be positive.")
        if unit not in self.allowed_units: 
            raise ValidationError("Invalid unit.")
        self.name = name 
        self.quantity = quantity
        self.unit = unit
    def to_dict(self):
        return {
            "name": self.name, 
            "quantity": self.quantity, 
            "unit": self.unit
        }
class Recipe: 
    def __init__(self, recipe_id, name, ingredients, steps,
                 minutes, servings, difficulty):
        if minutes <= 0 or servings <= 0:
            raise ValidationError("Time and servings must be positive.")
        if not name.strip() or not ingredients or not steps: 
            raise ValidationError("Recipe information is incomplete.")
        if difficulty not in ["easy", "medium", "hard"]:
            raise ValidationError("Invalid difficulty.")
        self.recipe_id = recipe_id
        self.name = name
        self.ingredients = ingredients
        self.steps = steps
        self.minutes = minutes
        self.servings = servings
        self.difficulty = difficulty
    def display(self):
        return f"{self.recipe_id}: {self.name} ({self.minutes} minutes)"
    def scale(self, new_servings):
        if new_servings <= 0:
            raise ValidationError("Servings must be positive.")
        factor = new_servings / self.servings
        return [
            Ingredient(i.name, round(i.quantity * factor, 4), i.unit)
            for i in self.ingredients
        ]
    def to_dict(self):
        return {
            "recipe_id": self.recipe_id, 
            "name": self.name, 
            "ingredients": [i.to_dict() for i in self.ingredients], 
            "steps": self.steps,
            "minutes": self.minutes,
            "servings": self.servings, 
            "difficulty": self.difficulty
        }

class MealRecipe(Recipe):
    def __init__(self, *args, meal_type="dinner"):
        super().__init__(*args)
        self.meal_type = meal_type 
    def display(self):
        return super().display() + f" | Meal: {self.meal_type}"
    def to_dict(self):
        data = super().to_dict()
        data["category"] = "meal"
        data["meal_type"] = self.meal_type 
        return data
    
class DessertRecipe(Recipe):
    def __init__(self, *args, chilled=False):
        super().__init__(*args)
        self.chilled = chilled 
    def display(self):
        return super().display() + f" | Chilled: {self.chilled}"
    def to_dict(self):
        data =super().to_dict()
        data["category"] = "dessert"
        data["chilled"] = self.chilled
        return data

def recipe_from_dict(data):
    ingredients = [
        Ingredient(i["name"], i["quantity"], i["unit"])
        for i in data["ingredients"]
    ]
    args = (
        data["recipe_id"],
        data["name"],
        ingredients, 
        data["steps"],
        data["minutes"],
        data["servings"],
        data["difficulty"]
    )
    if data["category"] == "dessert":
        return DessertRecipe(*args, chilled=data.get("chilled", False))
    return MealRecipe(*args, meal_type=data.get("meal_type", "dinner"))