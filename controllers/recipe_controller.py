"""Recipe controller: retrieval and persistence helpers.

This module provides a controller layer for managing recipes.
It handles fetching, creating, updating, and deleting recipes from the database.
"""

from models.recipe import Recipe
from models.recipe_status import RecipeStatus
from sql import SQL
from typing import Optional, List


class RecipeController:
    """Controller handling recipe-related database operations."""

    def __init__(self, db: SQL):
        """Initialize with a database instance."""
        self.db = db

    def get_all(self) -> List[Recipe]:
        """Return all recipes from users who are not private.
        
        Returns:
            List[Recipe]: list of all public recipes
        """
        rows = self.db.execute(
            "SELECT recipes.* FROM recipes JOIN users ON recipes.user_id = users.id WHERE users.private_account = 0"
        )
        recipes = []
        for row in rows:
            recipe = self._row_to_recipe(row)
            recipes.append(recipe)
        return recipes

    def get_by_id(self, recipe_id: int, private_account: int=0, user_id: int=0) -> Optional[Recipe]:
        """Return a recipe by ID.
        
        Args:
            recipe_id (int): the recipe ID
            
        Returns:
            Optional[Recipe]: the recipe or None if not found
        """
        if private_account == 1:
            query=(
                "SELECT recipes.* FROM recipes JOIN users ON recipes.user_id = users.id "
                "WHERE users.private_account = ? AND recipes.status = 'valide' AND recipes.id = ? and recipes.user_id = ?"
            )
            rows = self.db.execute(query, private_account, recipe_id, user_id)
        else:
            query=(
                "SELECT recipes.* FROM recipes JOIN users ON recipes.user_id = users.id "
                "WHERE users.private_account = 0 AND recipes.status = 'valide' AND recipes.id = ?"
            )
            rows = self.db.execute(query, recipe_id)

        print(rows)
        if not rows:
            return None
        return self._row_to_recipe(rows[0])
    
    def get_by_id_admin(self, recipe_id: int) -> Optional[Recipe]:
        """Return a recipe by ID for admin view.
        
        Args:
            recipe_id (int): the recipe ID
            
        Returns:
            Optional[Recipe]: the recipe or None if not found
        """
        rows = self.db.execute("SELECT * FROM recipes WHERE recipes.id = ?", recipe_id)

        if not rows:
            return None
        return self._row_to_recipe(rows[0])

    def get_by_user_id(self, user_id: int) -> List[Recipe]:
        """Return all recipes created by a user.
        
        Args:
            user_id (int): the user ID
        Returns:
            List[Recipe]: list of recipes created by the user
        """
        rows = self.db.execute("SELECT * FROM recipes WHERE user_id = ?", user_id)
        recipes = []
        for row in rows:
            recipe = self._row_to_recipe(row)
            recipes.append(recipe)
        return recipes

    def get_accessible(self) -> List[Recipe]:
        """Return recipes visible for a user: their own + public ones

        Returns:
            List[Recipe]: list of accessible recipes
        """

        rows = self.db.execute("SELECT recipes.* FROM recipes JOIN users ON recipes.user_id = users.id WHERE users.private_account = 0 AND recipes.status = 'valide'")

        recipes = []
        for row in rows:
            recipe = self._row_to_recipe(row)
            recipes.append(recipe)
        return recipes
    
    def get_admin(self) -> List[Recipe]:
        """Return recipes visible for a user: their own + public ones."""
        rows = self.db.execute("SELECT * FROM recipes ORDER BY status, id DESC")

        recipes = []
        for row in rows:
            recipe = self._row_to_recipe(row)
            recipes.append(recipe)
        return recipes

    def create(self, recipe: Recipe, user_id: int) -> int:
        """Create a new recipe in the database.
        
        Args:
            recipe (Recipe): the recipe object
            user_id (int): the ID of the user creating the recipe
            
        Returns:
            int: the newly created recipe's ID
        """
        recipe_id = self.db.execute(
            "INSERT INTO recipes (title, description, ingredients, instructions, rating, user_id) VALUES (?, ?, ?, ?, ?, ?)",
            recipe.title,
            recipe.description,
            recipe.ingredients,
            recipe.instructions,
            recipe.rating,
            user_id
        )

        # Ensure the status history has an initial entry for this recipe.
        # Fetch the actual status (DB default may apply) then insert into recipe_statuses.
        try:
            rows = self.db.execute("SELECT status FROM recipes WHERE id = ?", recipe_id)
            status = rows[0]['status'] if rows and 'status' in rows[0] else recipe.status if hasattr(recipe, 'status') else 'à valider'
        except Exception:
            status = getattr(recipe, 'status', 'à valider')

        self.db.execute(
            "INSERT INTO recipe_statuses (recipe_id, status, notes) VALUES (?, ?, ?)",
            recipe_id, status, None
        )

        return recipe_id

    def delete(self, recipe_id: int) -> bool:
        """Delete a recipe by ID.
        
        Args:
            recipe_id (int): the recipe ID to delete
            
        Returns:
            bool: True if successful
        """
        self.db.execute("DELETE FROM recipes WHERE id = ?", recipe_id)
        return True

    def update_status(self, recipe_id: int, status: str, notes: str = None) -> bool:
        """Update the status of a recipe.
        
        Args:
            recipe_id (int): the recipe ID
            status (str): new status ('à valider', 'à modifier', 'validé', 'refusé')
            notes (str): optional notes about the status change
            
        Returns:
            bool: True if successful
        """
        valid_statuses = ['a valider', 'a modifier', 'valide', 'refuse']
        if status not in valid_statuses:
            raise ValueError(f"Invalid status: {status}")
        
        # Update the current status in recipes table
        self.db.execute("UPDATE recipes SET status = ? WHERE id = ?", status, recipe_id)
        
        # Log the status change in recipe_statuses table
        self.db.execute(
            "INSERT INTO recipe_statuses (recipe_id, status, notes) VALUES (?, ?, ?)",
            recipe_id, status, notes
        )
        return True

    def get_status_history(self, recipe_id: int) -> List[RecipeStatus]:
        """Get the status history for a recipe.
        
        Args:
            recipe_id (int): the recipe ID
            
        Returns:
            List[RecipeStatus]: list of status records
        """
        rows = self.db.execute(
            "SELECT * FROM recipe_statuses WHERE recipe_id = ? ORDER BY created_at DESC",
            recipe_id
        )
        statuses = []
        for row in rows:
            status = RecipeStatus(row['recipe_id'], row['status'], row['notes'])
            status.id = row['id']
            status.created_at = row['created_at']
            statuses.append(status)
        return statuses

    def _row_to_recipe(self, row: dict) -> Recipe:
        """Convert a database row to a Recipe object.
        
        Args:
            row (dict): database row
            
        Returns:
            Recipe: recipe object
        """
        recipe = Recipe(row['title'], row['description'], row['ingredients'], row['instructions'], row['rating'])
        recipe.id = row['id']
        recipe.user_id = row.get('user_id')
        recipe.status = row.get('status', 'à valider')
        return recipe
