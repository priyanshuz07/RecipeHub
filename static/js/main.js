document.addEventListener('DOMContentLoaded', function () {
    // Mobile navigation drawer toggle
    const navToggle = document.getElementById('navToggle');
    const mainNav = document.getElementById('mainNav');
    if (navToggle && mainNav) {
        navToggle.addEventListener('click', function () {
            const isOpen = mainNav.classList.toggle('is-open');
            navToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        });
    }

    // Dismissible flash alerts
    document.querySelectorAll('.alert-close').forEach(function (button) {
        button.addEventListener('click', function () {
            const alertBox = button.closest('.alert');
            if (alertBox) {
                alertBox.remove();
            }
        });
    });

    // Live image preview on recipe add/edit form
    const fileInput = document.querySelector('input[type="file"][name="image"]');
    const previewBox = document.getElementById('imagePreviewBox');
    const previewImg = document.getElementById('imagePreview');

    if (fileInput && previewBox && previewImg) {
        fileInput.addEventListener('change', function (event) {
            const file = event.target.files && event.target.files[0];
            if (!file) {
                return;
            }
            const reader = new FileReader();
            reader.onload = function (e) {
                previewImg.src = e.target.result;
                previewBox.style.display = 'block';
            };
            reader.readAsDataURL(file);
        });
    }

    // Interactive ingredient checkboxes on recipe detail page
    document.querySelectorAll('.js-ingredient-checkbox').forEach(function (checkbox) {
        checkbox.addEventListener('change', function () {
            const label = checkbox.closest('.ingredient-check');
            if (label) {
                label.classList.toggle('is-checked', checkbox.checked);
            }
        });
    });

    // Progressive AJAX toggle for favourite buttons
    document.querySelectorAll('.js-favourite-form').forEach(function (form) {
        form.addEventListener('submit', async function (event) {
            event.preventDefault();
            const formData = new FormData(form);
            try {
                const response = await fetch(form.action, {
                    method: 'POST',
                    body: formData,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest',
                    },
                });
                if (!response.ok) {
                    form.submit();
                    return;
                }
                const data = await response.json();

                if (form.dataset.detail === 'true') {
                    const btn = form.querySelector('.js-fav-detail-btn');
                    const heart = form.querySelector('.heart-symbol');
                    const text = form.querySelector('.fav-btn-text');
                    const countEl = form.querySelector('.fav-count');

                    if (btn) {
                        btn.classList.toggle('btn-saved', data.is_favourited);
                        btn.classList.toggle('btn-outline', !data.is_favourited);
                    }
                    if (heart) {
                        heart.innerHTML = data.is_favourited ? '&#9829;' : '&#9825;';
                    }
                    if (text) {
                        text.textContent = data.is_favourited ? 'Saved in Favourites' : 'Save to Favourites';
                    }
                    if (countEl) {
                        countEl.textContent = data.count;
                    }
                } else {
                    const btn = form.querySelector('.fav-icon-btn');
                    const heart = form.querySelector('.heart-symbol');
                    if (btn) {
                        btn.classList.toggle('is-saved', data.is_favourited);
                        btn.setAttribute(
                            'aria-label',
                            data.is_favourited ? 'Remove from favourites' : 'Save to favourites'
                        );
                        btn.setAttribute(
                            'title',
                            data.is_favourited ? 'Saved in Favourites' : 'Save to Favourites'
                        );
                    }
                    if (heart) {
                        heart.innerHTML = data.is_favourited ? '&#9829;' : '&#9825;';
                    }
                }
            } catch (err) {
                form.submit();
            }
        });
    });
});
