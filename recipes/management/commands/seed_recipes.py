from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFilter

from recipes.models import Recipe


SAMPLE_RECIPES = [
    {
        'title': 'Lemon Ricotta Pancakes with Warm Berry Compote',
        'category': Recipe.CATEGORY_BREAKFAST,
        'cooking_time': 25,
        'author': 'chef_clara',
        'palette': ('#EDE3D2', '#D8C49E', '#E3B23C', '#7A2E4D'),
        'style': 'pancakes',
        'ingredients': (
            '1 cup all-purpose flour\n'
            '3/4 cup whole-milk ricotta cheese\n'
            '2 large eggs, separated\n'
            '3/4 cup milk\n'
            '1 tbsp fresh lemon zest\n'
            '2 tbsp sugar\n'
            '1 tsp baking powder\n'
            '1 cup mixed berries\n'
            '2 tbsp maple syrup'
        ),
        'preparation_steps': (
            'Whisk flour, sugar, baking powder, and a pinch of salt in a mixing bowl.\n'
            'In another bowl, stir together ricotta, egg yolks, milk, and lemon zest until smooth.\n'
            'Whip egg whites to soft peaks and gently fold them into the batter.\n'
            'Cook ladlefuls on a lightly buttered skillet over medium heat for 2 to 3 minutes per side.\n'
            'Simmer berries with maple syrup for 5 minutes and spoon warmly over stacked pancakes.'
        ),
    },
    {
        'title': 'Avocado & Poached Egg Sourdough Toast',
        'category': Recipe.CATEGORY_BREAKFAST,
        'cooking_time': 15,
        'author': 'chef_marco',
        'palette': ('#E8E3D5', '#C7B89B', '#7B9E4B', '#F0B83A'),
        'style': 'toast',
        'ingredients': (
            '2 thick slices rustic sourdough bread\n'
            '1 ripe avocado\n'
            '2 fresh eggs\n'
            '1 tsp white vinegar\n'
            '1 tbsp extra-virgin olive oil\n'
            '1/2 tsp red chili flakes\n'
            'Flaky sea salt and cracked black pepper\n'
            'Fresh microgreens for garnish'
        ),
        'preparation_steps': (
            'Toast sourdough slices until crisp and golden brown around the edges.\n'
            'Mash the avocado with olive oil, sea salt, and a squeeze of lemon juice.\n'
            'Bring a pot of water to a gentle simmer, add vinegar, and poach eggs for 3 minutes.\n'
            'Spread seasoned avocado generously over warm toast.\n'
            'Top each slice with a poached egg, chili flakes, black pepper, and fresh microgreens.'
        ),
    },
    {
        'title': 'Mediterranean Chickpea & Quinoa Harvest Bowl',
        'category': Recipe.CATEGORY_LUNCH,
        'cooking_time': 25,
        'author': 'chef_clara',
        'palette': ('#EAE2D3', '#C9B79C', '#556B2F', '#C7513D'),
        'style': 'bowl',
        'ingredients': (
            '1 cup cooked tri-color quinoa\n'
            '1 can chickpeas, drained and rinsed\n'
            '1 cup cherry tomatoes, halved\n'
            '1/2 English cucumber, diced\n'
            '1/4 cup Kalamata olives\n'
            '1/3 cup crumbled feta cheese\n'
            '3 tbsp olive oil\n'
            '2 tbsp fresh lemon juice\n'
            '1 tsp dried oregano'
        ),
        'preparation_steps': (
            'Warm chickpeas in a skillet with 1 tbsp olive oil and oregano for 5 minutes until fragrant.\n'
            'Divide cooked quinoa into two deep serving bowls as the base.\n'
            'Arrange cherry tomatoes, diced cucumber, olives, and spiced chickpeas over the quinoa.\n'
            'Whisk remaining olive oil, lemon juice, salt, and pepper into a bright dressing.\n'
            'Drizzle dressing over the bowls and finish with crumbled feta cheese.'
        ),
    },
    {
        'title': 'Roasted Tomato & Basil Bisque with Garlic Croutons',
        'category': Recipe.CATEGORY_LUNCH,
        'cooking_time': 40,
        'author': 'chef_marco',
        'palette': ('#EDE4D6', '#D5C5AF', '#BA412C', '#5C7B3A'),
        'style': 'soup',
        'ingredients': (
            '1 kg ripe plum tomatoes, halved\n'
            '1 medium yellow onion, quartered\n'
            '4 cloves garlic, peeled\n'
            '3 tbsp extra-virgin olive oil\n'
            '2 cups vegetable broth\n'
            '1/2 cup fresh basil leaves\n'
            '1/4 cup heavy cream or coconut milk\n'
            '1 cup cubed baguette for croutons'
        ),
        'preparation_steps': (
            'Preheat oven to 200°C and toss tomatoes, onion, and garlic with olive oil, salt, and pepper.\n'
            'Roast for 30 minutes until tomato skins blister and edges caramelize.\n'
            'Transfer roasted vegetables to a pot with broth and fresh basil; simmer 5 minutes.\n'
            'Blend until silky smooth, then swirl in cream and adjust seasoning.\n'
            'Serve hot topped with crisp pan-toasted garlic croutons and basil oil.'
        ),
    },
    {
        'title': 'Herb-Crusted Garlic Butter Salmon & Asparagus',
        'category': Recipe.CATEGORY_DINNER,
        'cooking_time': 30,
        'author': 'chef_clara',
        'palette': ('#E8E2D7', '#BEB4A2', '#DE7A54', '#556B2F'),
        'style': 'plate',
        'ingredients': (
            '2 salmon fillets (180g each)\n'
            '1 bunch fresh asparagus, trimmed\n'
            '2 tbsp unsalted butter, softened\n'
            '2 cloves garlic, finely minced\n'
            '1 tbsp chopped fresh parsley and dill\n'
            '1 lemon, sliced\n'
            '1 tbsp olive oil\n'
            'Salt and freshly ground pepper'
        ),
        'preparation_steps': (
            'Preheat oven to 200°C and line a baking sheet with parchment paper.\n'
            'Mix softened butter with minced garlic, parsley, dill, and lemon zest.\n'
            'Arrange salmon fillets and asparagus spears on the sheet; drizzle asparagus with olive oil.\n'
            'Spread herb butter evenly across the salmon and place lemon slices alongside.\n'
            'Roast for 14 to 16 minutes until salmon flakes easily and asparagus is tender-crisp.'
        ),
    },
    {
        'title': 'Creamy Mushroom & Spinach Tagliatelle',
        'category': Recipe.CATEGORY_DINNER,
        'cooking_time': 25,
        'author': 'chef_marco',
        'palette': ('#EFE7D8', '#D1C0A5', '#8C6239', '#4E6B31'),
        'style': 'pasta',
        'ingredients': (
            '250g tagliatelle pasta\n'
            '300g cremini mushrooms, sliced\n'
            '2 cups baby spinach leaves\n'
            '3 cloves garlic, minced\n'
            '2 tbsp olive oil and 1 tbsp butter\n'
            '3/4 cup vegetable or chicken stock\n'
            '1/2 cup heavy cream\n'
            '1/3 cup grated Parmesan cheese'
        ),
        'preparation_steps': (
            'Boil salted water and cook tagliatelle until al dente; reserve 1/2 cup pasta water.\n'
            'Sauté sliced mushrooms in olive oil and butter over medium-high heat until deeply browned.\n'
            'Add minced garlic and cook 1 minute until aromatic.\n'
            'Pour in stock and cream, simmering until slightly thickened, then stir in spinach and Parmesan.\n'
            'Toss pasta in the silky mushroom sauce, adding splashes of pasta water as needed.'
        ),
    },
    {
        'title': 'Crispy Rosemary & Sea Salt Baked Zucchini Fries',
        'category': Recipe.CATEGORY_SNACKS,
        'cooking_time': 25,
        'author': 'chef_clara',
        'palette': ('#ECE4D5', '#C7B89E', '#7F9C4C', '#D9A441'),
        'style': 'fries',
        'ingredients': (
            '2 medium zucchini, cut into batons\n'
            '1/2 cup panko breadcrumbs\n'
            '1/3 cup finely grated Parmesan\n'
            '1 tsp finely chopped fresh rosemary\n'
            '1 egg, lightly beaten\n'
            '1/2 tsp garlic powder\n'
            'Sea salt and lemon-garlic yogurt dip'
        ),
        'preparation_steps': (
            'Preheat oven to 220°C and set a wire rack over a baking tray.\n'
            'Combine panko, Parmesan, chopped rosemary, garlic powder, and salt in a shallow dish.\n'
            'Dip zucchini batons into beaten egg, then press into the breadcrumb mixture to coat.\n'
            'Arrange in a single layer on the rack without crowding.\n'
            'Bake for 18 to 20 minutes until golden and crisp; serve warm with yogurt dip.'
        ),
    },
    {
        'title': 'Smoky Paprika Roasted Chickpeas & Trail Crunch',
        'category': Recipe.CATEGORY_SNACKS,
        'cooking_time': 30,
        'author': 'chef_marco',
        'palette': ('#EEE5D5', '#CEBC9E', '#C45A2C', '#8C6E3C'),
        'style': 'bowl',
        'ingredients': (
            '2 cans chickpeas, drained and patted dry\n'
            '2 tbsp olive oil\n'
            '1 tsp smoked paprika\n'
            '1/2 tsp ground cumin\n'
            '1/2 tsp sea salt\n'
            '1/4 cup toasted pumpkin seeds\n'
            '1/4 cup almonds, roughly chopped'
        ),
        'preparation_steps': (
            'Preheat oven to 200°C and dry chickpeas thoroughly with a clean kitchen towel.\n'
            'Toss chickpeas on a rimmed baking sheet with olive oil until evenly coated.\n'
            'Roast for 22 to 25 minutes, shaking the pan halfway through, until crunchy.\n'
            'Transfer warm chickpeas to a bowl and immediately toss with paprika, cumin, and sea salt.\n'
            'Cool slightly and fold in toasted pumpkin seeds and chopped almonds.'
        ),
    },
    {
        'title': 'Dark Chocolate Olive Oil Sea Salt Tart',
        'category': Recipe.CATEGORY_DESSERTS,
        'cooking_time': 45,
        'author': 'chef_clara',
        'palette': ('#ECE4D7', '#C9B8A3', '#4A2C22', '#6C7D3E'),
        'style': 'tart',
        'ingredients': (
            '1 1/2 cups chocolate cookie crumbs\n'
            '5 tbsp melted butter\n'
            '200g 70% dark chocolate, finely chopped\n'
            '3/4 cup heavy cream\n'
            '3 tbsp fruity extra-virgin olive oil\n'
            '1 tsp vanilla extract\n'
            'Flaky sea salt for topping'
        ),
        'preparation_steps': (
            'Mix cookie crumbs with melted butter and press firmly into a 9-inch tart pan; bake 10 minutes at 180°C.\n'
            'Heat cream until just simmering, then pour over chopped dark chocolate in a heatproof bowl.\n'
            'Let sit 3 minutes, then whisk slowly until glossy and smooth.\n'
            'Whisk in extra-virgin olive oil and vanilla extract until emulsified.\n'
            'Pour ganache into cooled crust, chill 2 hours until set, and finish with flaky sea salt.'
        ),
    },
    {
        'title': 'Honey Baked Figs with Whipped Mascarpone & Pistachios',
        'category': Recipe.CATEGORY_DESSERTS,
        'cooking_time': 20,
        'author': 'chef_marco',
        'palette': ('#EFE6D7', '#D6C4AD', '#7B3654', '#748E43'),
        'style': 'figs',
        'ingredients': (
            '8 fresh black figs, halved lengthwise\n'
            '2 tbsp wildflower honey\n'
            '1 tsp fresh thyme leaves\n'
            '1/2 cup mascarpone cheese\n'
            '2 tbsp Greek yogurt\n'
            '1/4 cup shelled pistachios, crushed\n'
            '1/2 tsp orange zest'
        ),
        'preparation_steps': (
            'Preheat oven to 190°C and arrange halved figs cut-side up in a small baking dish.\n'
            'Drizzle figs with honey and scatter fresh thyme leaves over top.\n'
            'Roast for 12 to 15 minutes until figs soften and juices bubble.\n'
            'Whip mascarpone, Greek yogurt, and orange zest together until light and airy.\n'
            'Spoon mascarpone onto dessert plates, top with warm honeyed figs, and sprinkle with pistachios.'
        ),
    },
]


def render_magazine_dish_image(title, palette, style):
    """Create a warm, editorial overhead dish photograph-style image using Pillow."""
    width, height = 960, 720
    bg_hex, linen_hex, primary_hex, accent_hex = palette

    img = Image.new('RGB', (width, height), bg_hex)
    draw = ImageDraw.Draw(img)

    # Subtle tabletop texture bands
    draw.rectangle([0, 0, width, height], fill=bg_hex)
    draw.polygon([(0, height), (width, height - 180), (width, height)], fill=linen_hex)
    draw.polygon([(0, 0), (320, 0), (0, 260)], fill=linen_hex)

    # Soft shadow under ceramic plate
    shadow = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow)
    s_draw.ellipse([235, 118, 755, 638], fill=(45, 35, 25, 55))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    img = Image.alpha_composite(img.convert('RGBA'), shadow).convert('RGB')
    draw = ImageDraw.Draw(img)

    # Ceramic plate
    cx, cy = 480, 360
    draw.ellipse([cx - 250, cy - 250, cx + 250, cy + 250], fill='#FAF7F2', outline='#DDD3C2', width=4)
    draw.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], fill='#FFFDF9', outline='#EDE5D8', width=2)

    # Dish composition by style
    if style == 'pancakes':
        for offset in (35, 12, -12):
            draw.ellipse([cx - 115, cy - 85 + offset, cx + 115, cy + 85 + offset], fill=primary_hex, outline='#B88622', width=3)
        draw.ellipse([cx - 48, cy - 52, cx + 48, cy + 16], fill=accent_hex)
        draw.ellipse([cx - 65, cy - 20, cx - 25, cy + 18], fill='#5A1E36')
        draw.ellipse([cx + 22, cy - 25, cx + 60, cy + 12], fill='#8F395B')
    elif style == 'toast':
        draw.rounded_rectangle([cx - 135, cy - 110, cx + 135, cy + 110], radius=28, fill='#C99A5B', outline='#9E743E', width=4)
        draw.rounded_rectangle([cx - 110, cy - 85, cx + 110, cy + 85], radius=20, fill=primary_hex)
        draw.ellipse([cx - 58, cy - 50, cx + 58, cy + 50], fill='#FFFDF7', outline='#E8E0D2', width=2)
        draw.ellipse([cx - 26, cy - 24, cx + 26, cy + 24], fill=accent_hex)
    elif style in ('bowl', 'soup'):
        draw.ellipse([cx - 185, cy - 185, cx + 185, cy + 185], fill=primary_hex)
        if style == 'soup':
            draw.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], fill=primary_hex)
            draw.arc([cx - 95, cy - 95, cx + 95, cy + 95], 20, 290, fill='#FBF5EC', width=10)
            draw.ellipse([cx - 30, cy - 18, cx - 2, cy + 10], fill=accent_hex)
            draw.ellipse([cx + 12, cy - 35, cx + 38, cy - 8], fill=accent_hex)
        else:
            draw.chord([cx - 170, cy - 170, cx + 170, cy + 170], 0, 180, fill='#E6D7B9')
            draw.chord([cx - 170, cy - 170, cx + 170, cy + 170], 180, 360, fill=accent_hex)
            draw.ellipse([cx - 70, cy - 60, cx + 10, cy + 20], fill=primary_hex)
            draw.ellipse([cx + 20, cy + 10, cx + 90, cy + 80], fill='#F7F1E5')
    elif style == 'pasta':
        for r in range(155, 25, -22):
            draw.arc([cx - r, cy - r, cx + r, cy + r], 15, 340, fill='#E5C67E', width=12)
        for dx, dy in [(-75, -55), (55, -60), (-20, 45), (75, 40), (-90, 25)]:
            draw.ellipse([cx + dx - 24, cy + dy - 16, cx + dx + 24, cy + dy + 16], fill=primary_hex)
        for dx, dy in [(-35, -75), (30, -15), (-55, 65)]:
            draw.ellipse([cx + dx - 18, cy + dy - 12, cx + dx + 18, cy + dy + 12], fill=accent_hex)
    elif style == 'tart':
        draw.ellipse([cx - 155, cy - 155, cx + 155, cy + 155], fill='#3B2118', outline='#6B442A', width=14)
        draw.ellipse([cx - 132, cy - 132, cx + 132, cy + 132], fill=primary_hex)
        draw.ellipse([cx - 75, cy - 55, cx - 55, cy - 35], fill='#EFECE6')
        draw.ellipse([cx + 42, cy + 30, cx + 62, cy + 50], fill=accent_hex)
    elif style == 'figs':
        for dx, dy in [(-75, -45), (45, -55), (-55, 55), (65, 45)]:
            draw.ellipse([cx + dx - 42, cy + dy - 52, cx + dx + 42, cy + dy + 52], fill=primary_hex)
            draw.ellipse([cx + dx - 28, cy + dy - 36, cx + dx + 28, cy + dy + 36], fill='#C95B6E')
        draw.ellipse([cx - 48, cy - 40, cx + 48, cy + 40], fill='#FBF7EE')
        draw.ellipse([cx - 18, cy - 14, cx + 12, cy + 12], fill=accent_hex)
    else:
        # Plate or fries composition
        draw.rounded_rectangle([cx - 130, cy - 75, cx + 130, cy + 35], radius=24, fill=primary_hex)
        for offset in (-80, -30, 20, 70):
            draw.rounded_rectangle([cx + offset - 12, cy + 45, cx + offset + 12, cy + 145], radius=8, fill=accent_hex)
        draw.ellipse([cx - 40, cy - 125, cx + 40, cy - 75], fill='#F4D35E')

    # Garnish herb leaves
    for hx, hy in [(cx - 175, cy - 130), (cx + 160, cy + 120), (cx + 155, cy - 145)]:
        draw.ellipse([hx - 14, hy - 7, hx + 14, hy + 7], fill=accent_hex)

    # Subtle vignette / warm editorial polish
    buf = BytesIO()
    img.save(buf, format='JPEG', quality=90)
    buf.seek(0)
    return buf.getvalue()


class Command(BaseCommand):
    help = 'Seed RecipeHub with 10 sample recipes and demo chef accounts.'

    def handle(self, *args, **options):
        clara, _ = User.objects.get_or_create(
            username='chef_clara',
            defaults={'email': 'clara@recipehub.local'},
        )
        if not clara.has_usable_password():
            clara.set_password('recipehub123')
            clara.save()

        marco, _ = User.objects.get_or_create(
            username='chef_marco',
            defaults={'email': 'marco@recipehub.local'},
        )
        if not marco.has_usable_password():
            marco.set_password('recipehub123')
            marco.save()

        authors = {'chef_clara': clara, 'chef_marco': marco}
        created_count = 0

        for idx, item in enumerate(SAMPLE_RECIPES, start=1):
            recipe, created = Recipe.objects.get_or_create(
                title=item['title'],
                defaults={
                    'category': item['category'],
                    'cooking_time': item['cooking_time'],
                    'ingredients': item['ingredients'],
                    'preparation_steps': item['preparation_steps'],
                    'author': authors[item['author']],
                },
            )
            if created or not recipe.image:
                image_bytes = render_magazine_dish_image(
                    item['title'], item['palette'], item['style']
                )
                filename = f'sample_recipe_{idx}.jpg'
                recipe.image.save(filename, ContentFile(image_bytes), save=True)
                created_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Seeded {created_count} sample recipes (total in database: {Recipe.objects.count()}).'
            )
        )
