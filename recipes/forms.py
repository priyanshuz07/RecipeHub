import os

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.core.files.uploadedfile import UploadedFile
from PIL import Image, UnidentifiedImageError

from .models import Recipe

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB


class RegisterForm(UserCreationForm):
    """Beginner-friendly user registration form."""

    email = forms.EmailField(
        required=False,
        widget=forms.EmailInput(attrs={'placeholder': 'you@example.com', 'class': 'form-input'}),
    )

    class Meta:
        model = User
        fields = ('username', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'placeholder': 'Choose a username',
            'class': 'form-input',
        })
        self.fields['password1'].widget.attrs.update({
            'placeholder': 'Create a password',
            'class': 'form-input',
        })
        self.fields['password2'].widget.attrs.update({
            'placeholder': 'Confirm your password',
            'class': 'form-input',
        })


class LoginForm(AuthenticationForm):
    """Styled login form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'placeholder': 'Enter your username',
            'class': 'form-input',
        })
        self.fields['password'].widget.attrs.update({
            'placeholder': 'Enter your password',
            'class': 'form-input',
        })


class RecipeForm(forms.ModelForm):
    """Form for creating and editing recipes with image validation."""

    class Meta:
        model = Recipe
        fields = ['title', 'category', 'cooking_time', 'ingredients', 'preparation_steps', 'image']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g., Herb Roasted Tomato Soup',
                'class': 'form-input',
            }),
            'category': forms.Select(attrs={'class': 'form-input'}),
            'cooking_time': forms.NumberInput(attrs={
                'min': 1,
                'max': 1440,
                'placeholder': 'Minutes (e.g., 30)',
                'class': 'form-input',
            }),
            'ingredients': forms.Textarea(attrs={
                'rows': 6,
                'placeholder': '2 tbsp olive oil\n4 ripe tomatoes\n1 clove garlic, minced',
                'class': 'form-input',
            }),
            'preparation_steps': forms.Textarea(attrs={
                'rows': 7,
                'placeholder': 'Preheat the oven to 200°C.\nRoast tomatoes with olive oil for 25 minutes.\nBlend until smooth and serve warm.',
                'class': 'form-input',
            }),
            'image': forms.ClearableFileInput(attrs={
                'accept': '.jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp',
                'class': 'form-file-input',
            }),
        }

    def clean_cooking_time(self):
        cooking_time = self.cleaned_data.get('cooking_time')
        if cooking_time is None or cooking_time < 1:
            raise forms.ValidationError('Cooking time must be at least 1 minute.')
        if cooking_time > 1440:
            raise forms.ValidationError('Cooking time cannot exceed 1440 minutes (24 hours).')
        return cooking_time

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if not image:
            raise forms.ValidationError('Please upload a photograph of your recipe.')

        # Only run upload checks on newly uploaded files
        if isinstance(image, UploadedFile):
            ext = os.path.splitext(image.name)[1].lower()
            if ext not in ALLOWED_IMAGE_EXTENSIONS:
                raise forms.ValidationError(
                    'Unsupported image format. Please upload a JPG, JPEG, PNG, or WEBP file.'
                )

            if image.size > MAX_IMAGE_SIZE_BYTES:
                raise forms.ValidationError('Image file size must be 5 MB or smaller.')

            try:
                img = Image.open(image)
                img.verify()
            except (UnidentifiedImageError, Exception):
                raise forms.ValidationError('The uploaded file is not a valid image.')
            finally:
                image.seek(0)

        return image
