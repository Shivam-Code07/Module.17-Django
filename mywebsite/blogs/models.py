from pathlib import Path

from django.db import models
from django.utils.text import slugify


def _post_image_upload_path(instance, filename, variant):
    """Create predictable image names from a post's slug."""
    extension = Path(filename).suffix.lower() or ".webp"
    slug = instance.slug.strip() if instance.slug else "untitled-post"
    return f"post_images/{variant}/{slug}{extension}"


def icon_image_upload_path(instance, filename):
    return _post_image_upload_path(instance, filename, "icon_1x1")


def card_image_upload_path(instance, filename):
    return _post_image_upload_path(instance, filename, "card_4x3")


def hero_image_upload_path(instance, filename):
    return _post_image_upload_path(instance, filename, "hero_16x9")


def author_image_upload_path(instance, filename):
    extension = Path(filename).suffix.lower() or ".webp"
    return f"author_images/{slugify(instance.get_full_name()) or 'author'}{extension}"


def image_exists(image):
    return bool(image and image.name and image.storage.exists(image.name))


def versioned_image_url(image):
    if not image_exists(image):
        return ""
    version = int(image.storage.get_modified_time(image.name).timestamp())
    return f"{image.url}?v={version}"

class Author(models.Model):
    first_name = models.CharField(max_length = 50)
    last_name = models.CharField(max_length = 50)
    email_addr = models.EmailField()
    profile_image = models.ImageField(
        upload_to=author_image_upload_path,
        blank=True,
        help_text="Square profile image. Recommended: 400 × 400. Leave blank to show the upload placeholder.",
    )

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def has_profile_image(self):
        return image_exists(self.profile_image)

    @property
    def profile_image_url(self):
        return versioned_image_url(self.profile_image)

    def __str__(self):
        return self.get_full_name()

class Tag(models.Model):
    caption = models.CharField(max_length = 20)

    def __str__(self):
        return self.caption

class Post(models.Model):
    title = models.CharField(max_length = 100)
    preview = models.CharField(max_length = 250)
    slug = models.SlugField(unique = True)
    card_image = models.ImageField(
        upload_to=card_image_upload_path,
        blank=True,
        help_text="4:3 image for Home and All Blog Posts cards. Recommended: 1200 × 900. Saved automatically as card_4x3/<post-slug>.<extension>.",
    )
    hero_image = models.ImageField(
        upload_to=hero_image_upload_path,
        blank=True,
        help_text="16:9 image for the full post page. Recommended: 1600 × 900. Saved automatically as hero_16x9/<post-slug>.<extension>.",
    )
    icon_image = models.ImageField(
        upload_to=icon_image_upload_path,
        blank=True,
        help_text="1:1 image for the author post list. Recommended: 400 × 400. Saved automatically as icon_1x1/<post-slug>.<extension>.",
    )
    date = models.DateTimeField(auto_now_add=True, editable=False)
    content = models.TextField()
    author = models.ForeignKey(Author , on_delete = models.SET_NULL, null=True)
    tag = models.ManyToManyField(Tag)

    def __str__(self):
        return self.title

    @property
    def has_card_image(self):
        return image_exists(self.card_image)

    @property
    def has_hero_image(self):
        return image_exists(self.hero_image)

    @property
    def has_icon_image(self):
        return image_exists(self.icon_image)

    @property
    def card_image_url(self):
        return versioned_image_url(self.card_image)

    @property
    def hero_image_url(self):
        return versioned_image_url(self.hero_image)

    @property
    def icon_image_url(self):
        return versioned_image_url(self.icon_image)

class Comment(models.Model):
    user_name = models.CharField(max_length=50)
    user_email = models.EmailField()
    comment_text = models.TextField(max_length=400)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name = "comments")
    comment_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user_name
