import json
import os 
from models import recipe_from_dict, ValidationError
from algorithms import merge_sort, binary_search, rank_recipes

class Cookbook:
    def __init__(self, filename):
        self.filename = filename
        self.recipes = []

    def load(self):
        if not os.path.exists(self.filename):
            return
        with open(self.filename, "r") as file:
            data = json.load(file)
        self.recipes = [recipe_from_dict(r) for r in data]
    
    def save(self):
        with open(self.filename, "w") as file:
            json.dump([r.to_dict() for r in self.recipes], file, indent=4)

    def add_recipe(self, recipe):
        if self.find_recipe(recipe.recipe_id) is not None:
            raise ValidationError("Recipe ID already exists.")
        self.recipes.append(recipe)
        self.save()
    def remove_recipe(self, recipe_id):
        recipe = self.find_recipe(recipe_id)
        if recipe is None:
            raise ValidationError("Recipe not found.")
        self.recipes.remove(recipe)
        self.save()

    def find_recipe(self, recipe_id):
        ordered = merge_sort(self.recipes, lambda r: r.recipe_id)
        return binary_search(ordered, recipe_id, lambda r: r.recipe_id)
    
    def list_recipes(self):
        return merge_sort(self.recipes, lambda r: r.name.lower())
    def search_recipes(self, keyword):
        return[
            r for r in self.recipes
            if keyword.lower() in r.name.lower()
        ]
    def recommend_recipes(self, available):
        return rank_recipes(self.recipes, available)
    
        