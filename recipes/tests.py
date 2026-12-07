import shutil
import tempfile
from io import BytesIO

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Favourite, Recipe


def make_test_image(name='dish.jpg', fmt='JPEG', size=(120, 120)):
    """Generate a valid in-memory image file for upload testing."""
    buf = BytesIO()
    img = Image.new('RGB', size, '#556B2F')
    img.save(buf, format=fmt)
    buf.seek(0)
    content_type = 'image/png' if fmt.upper() == 'PNG' else 'image/jpeg'
    return SimpleUploadedFile(name, buf.read(), content_type=content_type)


class RecipeHubTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.temp_media_dir = tempfile.mkdtemp()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.temp_media_dir, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.override = override_settings(MEDIA_ROOT=self.temp_media_dir)
        self.override.enable()
        self.addCleanup(self.override.disable)

        self.owner = User.objects.create_user(username='alice', password='StrongPassword123!')
        self.other_user = User.objects.create_user(username='bob', password='StrongPassword123!')

        self.breakfast_recipe = Recipe.objects.create(
            title='Honey Oat Pancakes',
            category=Recipe.CATEGORY_BREAKFAST,
            ingredients='1 cup oats\n1 egg\n1 tbsp honey',
            preparation_steps='Blend ingredients.\nCook on griddle.',
            cooking_time=20,
            image=make_test_image('pancakes.jpg'),
            author=self.owner,
        )
        self.dessert_recipe = Recipe.objects.create(
            title='Olive Oil Lemon Cake',
            category=Recipe.CATEGORY_DESSERTS,
            ingredients='2 cups flour\n1/2 cup olive oil\n2 lemons',
            preparation_steps='Mix batter.\nBake at 180C for 35 minutes.',
            cooking_time=45,
            image=make_test_image('cake.jpg'),
            author=self.other_user,
        )

    def test_cookie_isolation_settings(self):
        self.assertEqual(settings.SESSION_COOKIE_NAME, 'recipehub_session')
        self.assertEqual(settings.CSRF_COOKIE_NAME, 'recipehub_csrf')
        self.assertIsNone(settings.SESSION_COOKIE_DOMAIN)
        self.assertIsNone(settings.CSRF_COOKIE_DOMAIN)

    def test_user_registration_login_logout(self):
        reg_resp = self.client.post(reverse('recipes:register'), {
            'username': 'charlie',
            'email': 'charlie@example.com',
            'password1': 'ChefPass987!',
            'password2': 'ChefPass987!',
        })
        self.assertEqual(reg_resp.status_code, 302)
        self.assertTrue(User.objects.filter(username='charlie').exists())
        self.assertIn('recipehub_session', self.client.cookies)

        logout_resp = self.client.post(reverse('recipes:logout'))
        self.assertEqual(logout_resp.status_code, 302)

        login_resp = self.client.post(reverse('recipes:login'), {
            'username': 'charlie',
            'password': 'ChefPass987!',
        })
        self.assertEqual(login_resp.status_code, 302)

    def test_recipe_creation_and_detail_view(self):
        # Anonymous users cannot access create page
        anon_resp = self.client.get(reverse('recipes:recipe_create'))
        self.assertEqual(anon_resp.status_code, 302)

        self.client.login(username='alice', password='StrongPassword123!')
        response = self.client.post(reverse('recipes:recipe_create'), {
            'title': 'Garlic Herb Roast Chicken',
            'category': Recipe.CATEGORY_DINNER,
            'cooking_time': 60,
            'ingredients': '1 whole chicken\n4 cloves garlic\n2 tbsp olive oil',
            'preparation_steps': 'Season chicken.\nRoast at 200C for 60 minutes.',
            'image': make_test_image('chicken.png', fmt='PNG'),
        })
        self.assertEqual(response.status_code, 302)
        created = Recipe.objects.get(title='Garlic Herb Roast Chicken')
        self.assertEqual(created.author, self.owner)

        detail_resp = self.client.get(reverse('recipes:recipe_detail', args=[created.pk]))
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, 'Garlic Herb Roast Chicken')
        self.assertContains(detail_resp, '60 min')
        self.assertContains(detail_resp, '4 cloves garlic')

    def test_image_upload_validation(self):
        self.client.login(username='alice', password='StrongPassword123!')

        # Reject non-image extension
        bad_ext_file = SimpleUploadedFile('notes.txt', b'hello world', content_type='text/plain')
        resp_ext = self.client.post(reverse('recipes:recipe_create'), {
            'title': 'Invalid Ext Dish',
            'category': Recipe.CATEGORY_LUNCH,
            'cooking_time': 15,
            'ingredients': 'Bread',
            'preparation_steps': 'Toast bread',
            'image': bad_ext_file,
        })
        self.assertEqual(resp_ext.status_code, 200)
        self.assertFalse(Recipe.objects.filter(title='Invalid Ext Dish').exists())

        # Reject corrupted bytes disguised as .jpg
        corrupt_jpg = SimpleUploadedFile('fake.jpg', b'not-actually-an-image', content_type='image/jpeg')
        resp_corrupt = self.client.post(reverse('recipes:recipe_create'), {
            'title': 'Corrupt Image Dish',
            'category': Recipe.CATEGORY_LUNCH,
            'cooking_time': 15,
            'ingredients': 'Bread',
            'preparation_steps': 'Toast bread',
            'image': corrupt_jpg,
        })
        self.assertEqual(resp_corrupt.status_code, 200)
        self.assertFalse(Recipe.objects.filter(title='Corrupt Image Dish').exists())

        # Reject file larger than 5 MB
        oversized_file = SimpleUploadedFile(
            'huge.jpg', b'x' * (5 * 1024 * 1024 + 10), content_type='image/jpeg'
        )
        resp_size = self.client.post(reverse('recipes:recipe_create'), {
            'title': 'Oversized Dish',
            'category': Recipe.CATEGORY_LUNCH,
            'cooking_time': 15,
            'ingredients': 'Bread',
            'preparation_steps': 'Toast bread',
            'image': oversized_file,
        })
        self.assertEqual(resp_size.status_code, 200)
        self.assertFalse(Recipe.objects.filter(title='Oversized Dish').exists())

    def test_search_by_name_and_category(self):
        # Search by name
        resp_name = self.client.get(reverse('recipes:home'), {'q': 'Pancakes'})
        self.assertEqual(resp_name.status_code, 200)
        self.assertContains(resp_name, 'Honey Oat Pancakes')
        self.assertNotContains(resp_name, 'Olive Oil Lemon Cake')

        # Search by category keyword in search bar
        resp_cat_q = self.client.get(reverse('recipes:home'), {'q': 'Desserts'})
        self.assertContains(resp_cat_q, 'Olive Oil Lemon Cake')
        self.assertNotContains(resp_cat_q, 'Honey Oat Pancakes')

        # Filter by category pill
        resp_cat = self.client.get(reverse('recipes:home'), {'category': 'Breakfast'})
        self.assertContains(resp_cat, 'Honey Oat Pancakes')
        self.assertNotContains(resp_cat, 'Olive Oil Lemon Cake')

    def test_favourites_toggle_and_list(self):
        self.client.login(username='alice', password='StrongPassword123!')

        # Save another user's recipe via AJAX
        toggle_url = reverse('recipes:toggle_favourite', args=[self.dessert_recipe.pk])
        resp_add = self.client.post(
            toggle_url,
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(resp_add.status_code, 200)
        self.assertTrue(resp_add.json()['is_favourited'])
        self.assertTrue(
            Favourite.objects.filter(user=self.owner, recipe=self.dessert_recipe).exists()
        )

        # Verify in favourites list
        fav_page = self.client.get(reverse('recipes:favourites'))
        self.assertContains(fav_page, 'Olive Oil Lemon Cake')

        # Toggle again to remove
        resp_remove = self.client.post(
            toggle_url,
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(resp_remove.status_code, 200)
        self.assertFalse(resp_remove.json()['is_favourited'])
        self.assertFalse(
            Favourite.objects.filter(user=self.owner, recipe=self.dessert_recipe).exists()
        )

    def test_my_recipes_and_ownership_permissions(self):
        self.client.login(username='alice', password='StrongPassword123!')

        # My recipes shows only alice's recipe
        my_resp = self.client.get(reverse('recipes:my_recipes'))
        self.assertContains(my_resp, 'Honey Oat Pancakes')
        self.assertNotContains(my_resp, 'Olive Oil Lemon Cake')

        # Alice cannot edit or delete Bob's recipe
        edit_other_get = self.client.get(reverse('recipes:recipe_edit', args=[self.dessert_recipe.pk]))
        self.assertEqual(edit_other_get.status_code, 403)

        edit_other_post = self.client.post(reverse('recipes:recipe_edit', args=[self.dessert_recipe.pk]), {
            'title': 'Hacked Cake',
            'category': Recipe.CATEGORY_DESSERTS,
            'cooking_time': 10,
            'ingredients': 'Sugar',
            'preparation_steps': 'Mix',
        })
        self.assertEqual(edit_other_post.status_code, 403)
        self.dessert_recipe.refresh_from_db()
        self.assertEqual(self.dessert_recipe.title, 'Olive Oil Lemon Cake')

        del_other_post = self.client.post(reverse('recipes:recipe_delete', args=[self.dessert_recipe.pk]))
        self.assertEqual(del_other_post.status_code, 403)
        self.assertTrue(Recipe.objects.filter(pk=self.dessert_recipe.pk).exists())

        # Alice CAN edit and delete her own recipe
        edit_own_post = self.client.post(reverse('recipes:recipe_edit', args=[self.breakfast_recipe.pk]), {
            'title': 'Spiced Honey Oat Pancakes',
            'category': Recipe.CATEGORY_BREAKFAST,
            'cooking_time': 22,
            'ingredients': '1 cup oats\n1 egg\n1/2 tsp cinnamon',
            'preparation_steps': 'Blend.\nCook on pan.',
        })
        self.assertEqual(edit_own_post.status_code, 302)
        self.breakfast_recipe.refresh_from_db()
        self.assertEqual(self.breakfast_recipe.title, 'Spiced Honey Oat Pancakes')

        del_own_post = self.client.post(reverse('recipes:recipe_delete', args=[self.breakfast_recipe.pk]))
        self.assertEqual(del_own_post.status_code, 302)
        self.assertFalse(Recipe.objects.filter(pk=self.breakfast_recipe.pk).exists())
