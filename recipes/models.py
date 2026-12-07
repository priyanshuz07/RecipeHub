from django.contrib.auth.models import User
from django.db import models


class Recipe(models.Model):
    """Represents a user-submitted recipe in RecipeHub."""

    CATEGORY_BREAKFAST = 'Breakfast'
    CATEGORY_LUNCH = 'Lunch'
    CATEGORY_DINNER = 'Dinner'
    CATEGORY_SNACKS = 'Snacks'
    CATEGORY_DESSERTS = 'Desserts'

    CATEGORY_CHOICES = [
        (CATEGORY_BREAKFAST, 'Breakfast'),
        (CATEGORY_LUNCH, 'Lunch'),
        (CATEGORY_DINNER, 'Dinner'),
        (CATEGORY_SNACKS, 'Snacks'),
        (CATEGORY_DESSERTS, 'Desserts'),
    ]

    title = models.CharField(max_length=150)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    ingredients = models.TextField(help_text='Enter each ingredient on a new line.')
    preparation_steps = models.TextField(help_text='Enter each step on a new line.')
    cooking_time = models.PositiveIntegerField(help_text='Total cooking time in minutes.')
    image = models.ImageField(upload_to='recipes/')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recipes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def ingredient_list(self):
        """Return non-empty ingredient lines."""
        return [line.strip() for line in self.ingredients.splitlines() if line.strip()]

    def step_list(self):
        """Return non-empty preparation step lines."""
        return [line.strip() for line in self.preparation_steps.splitlines() if line.strip()]


class Favourite(models.Model):
    """Links a user to a saved favourite recipe."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favourites')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='favourited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['user', 'recipe'], name='unique_user_favourite')
        ]

    def __str__(self):
        return f'{self.user.username} -> {self.recipe.title}'
