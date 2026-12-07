from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import LoginForm, RecipeForm, RegisterForm
from .models import Favourite, Recipe


def home(request):
    """Display homepage recipe magazine feed with search and category filtering."""
    query = request.GET.get('q', '').strip()
    selected_category = request.GET.get('category', '').strip()

    recipes = Recipe.objects.select_related('author').all()

    if query:
        recipes = recipes.filter(
            Q(title__icontains=query) | Q(category__icontains=query)
        )

    valid_categories = [choice[0] for choice in Recipe.CATEGORY_CHOICES]
    if selected_category in valid_categories:
        recipes = recipes.filter(category=selected_category)
    else:
        selected_category = ''

    favourite_ids = set()
    if request.user.is_authenticated:
        favourite_ids = set(
            Favourite.objects.filter(user=request.user).values_list('recipe_id', flat=True)
        )

    featured_recipe = None
    if not query and not selected_category:
        featured_recipe = recipes.first()

    context = {
        'recipes': recipes,
        'featured_recipe': featured_recipe,
        'categories': valid_categories,
        'selected_category': selected_category,
        'query': query,
        'favourite_ids': favourite_ids,
    }
    return render(request, 'recipes/home.html', context)


def recipe_detail(request, pk):
    """Display full details for a single recipe."""
    recipe = get_object_or_404(Recipe.objects.select_related('author'), pk=pk)
    is_favourite = False
    if request.user.is_authenticated:
        is_favourite = Favourite.objects.filter(user=request.user, recipe=recipe).exists()

    context = {
        'recipe': recipe,
        'is_favourite': is_favourite,
        'is_owner': request.user.is_authenticated and recipe.author == request.user,
        'favourite_count': recipe.favourited_by.count(),
    }
    return render(request, 'recipes/recipe_detail.html', context)


@login_required
def recipe_create(request):
    """Allow an authenticated user to publish a new recipe."""
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)
            recipe.author = request.user
            recipe.save()
            messages.success(request, f'"{recipe.title}" has been published to RecipeHub!')
            return redirect('recipes:recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm()

    return render(request, 'recipes/recipe_form.html', {
        'form': form,
        'page_title': 'Share a New Recipe',
        'submit_label': 'Publish Recipe',
        'is_edit': False,
    })


@login_required
def recipe_edit(request, pk):
    """Allow only the recipe author to edit their recipe."""
    recipe = get_object_or_404(Recipe, pk=pk)
    if recipe.author != request.user:
        return render(request, 'recipes/forbidden.html', {'recipe': recipe}, status=403)

    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{recipe.title}" has been updated.')
            return redirect('recipes:recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm(instance=recipe)

    return render(request, 'recipes/recipe_form.html', {
        'form': form,
        'recipe': recipe,
        'page_title': f'Edit "{recipe.title}"',
        'submit_label': 'Save Changes',
        'is_edit': True,
    })


@login_required
def recipe_delete(request, pk):
    """Allow only the recipe author to delete their recipe."""
    recipe = get_object_or_404(Recipe, pk=pk)
    if recipe.author != request.user:
        return render(request, 'recipes/forbidden.html', {'recipe': recipe}, status=403)

    if request.method == 'POST':
        title = recipe.title
        recipe.delete()
        messages.success(request, f'"{title}" has been deleted.')
        return redirect('recipes:my_recipes')

    return render(request, 'recipes/recipe_confirm_delete.html', {'recipe': recipe})


@login_required
@require_POST
def toggle_favourite(request, pk):
    """Save or remove a recipe from the current user's favourites."""
    recipe = get_object_or_404(Recipe, pk=pk)
    favourite, created = Favourite.objects.get_or_create(user=request.user, recipe=recipe)

    if created:
        is_favourited = True
        status_message = f'Saved "{recipe.title}" to your favourites.'
    else:
        favourite.delete()
        is_favourited = False
        status_message = f'Removed "{recipe.title}" from your favourites.'

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'is_favourited': is_favourited,
            'count': recipe.favourited_by.count(),
            'message': status_message,
        })

    messages.info(request, status_message)
    next_url = request.POST.get('next')
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect('recipes:recipe_detail', pk=recipe.pk)


@login_required
def my_recipes(request):
    """Display recipes uploaded by the currently logged-in user."""
    recipes = Recipe.objects.filter(author=request.user).select_related('author')
    favourite_ids = set(
        Favourite.objects.filter(user=request.user).values_list('recipe_id', flat=True)
    )
    return render(request, 'recipes/my_recipes.html', {
        'recipes': recipes,
        'favourite_ids': favourite_ids,
    })


@login_required
def favourite_recipes(request):
    """Display recipes saved as favourites by the currently logged-in user."""
    recipes = Recipe.objects.filter(favourited_by__user=request.user).select_related('author')
    favourite_ids = set(recipes.values_list('id', flat=True))
    return render(request, 'recipes/favourites.html', {
        'recipes': recipes,
        'favourite_ids': favourite_ids,
    })


def register_view(request):
    """Register a new RecipeHub user account."""
    if request.user.is_authenticated:
        return redirect('recipes:home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to RecipeHub, {user.username}!')
            return redirect('recipes:home')
    else:
        form = RegisterForm()

    return render(request, 'recipes/register.html', {'form': form})


def login_view(request):
    """Authenticate and log in an existing user."""
    if request.user.is_authenticated:
        return redirect('recipes:home')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                return redirect(next_url)
            return redirect('recipes:home')
    else:
        form = LoginForm()

    return render(request, 'recipes/login.html', {
        'form': form,
        'next': request.GET.get('next', ''),
    })


@require_POST
def logout_view(request):
    """Log out the current user."""
    logout(request)
    messages.info(request, 'You have been logged out of RecipeHub.')
    return redirect('recipes:home')
