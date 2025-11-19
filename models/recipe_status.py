"""Recipe Status model representing recipe validation status."""


class RecipeStatus:
    """Represents a recipe status record."""

    def __init__(self, recipe_id: int, status: str, notes: str = None):
        """Initialize a recipe status.
        
        Args:
            recipe_id (int): the recipe ID
            status (str): status value ('à valider', 'à modifier', 'validé', 'refusé')
            notes (str): optional notes about the status change
        """
        self.recipe_id = recipe_id
        self.status = status
        self.notes = notes
        self.created_at = None
        self.id = None

    def __repr__(self):
        return f"<RecipeStatus recipe_id={self.recipe_id} status={self.status}>"
