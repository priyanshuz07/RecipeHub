from django.contrib import admin

from .models import Favourite, Recipe


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'cooking_time', 'author', 'created_at')
    list_filter = ('category', 'created_at')
    search_fields = ('title', 'ingredients', 'author__username')


@admin.register(Favourite)
class FavouriteAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipe', 'created_at')
    list_filter = ('created_at',)
