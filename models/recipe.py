"""
This module defines the `Recipie` class used by the application.
"""

class Recipe:
    """Simple recipe model.

    Attributes:
        title (str): the title of the recipe.
        description (str): a brief description of the recipe.
        ingredients (str): the ingredients required for the recipe.
        instructions (str): the cooking instructions for the recipe.
        id (int): optional unique identifier set elsewhere (e.g., DB).
    """

    def __init__(self, title, description, ingredients, instructions, rating=0):
        # Store the recipe details.
        self.title = title
        self.description = description
        self.ingredients = ingredients
        self.instructions = instructions
        self.user_id = None
        self.rating = rating
        self.id = None  # to be set externally, e.g., by the database
        self.status = 'à valider'  # default status

    def __repr__(self):
        """Return a developer-friendly string representation."""
        return f"<Recipie title={self.title}>"