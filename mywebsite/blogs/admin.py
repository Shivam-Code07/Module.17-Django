from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Post, Author, Tag, Comment
from .validators import validate_image_upload


class PostAdminForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = "__all__"

    def clean(self):
        cleaned_data = super().clean()
        if self.instance._state.adding:
            required_images = ("card_image", "hero_image", "icon_image")
            missing = [field for field in required_images if not cleaned_data.get(field)]
            if missing:
                raise ValidationError(
                    "Add all three post images: Card (4:3), Hero (16:9), and Icon (1:1)."
                )
        for field in ("icon_image", "card_image", "hero_image"):
            if image := cleaned_data.get(field):
                validate_image_upload(image)
        return cleaned_data


class PostAdmin(admin.ModelAdmin):
    form = PostAdminForm
    list_filter = ("tag", "author", "date")
    list_display = ("title", "image_variants", "post_date_24h", "author")
    prepopulated_fields = {"slug": ("title",)}
    fields = (
        "title", "slug", "preview", "content", "author", "tag",
        "icon_image", "card_image", "hero_image",
    )
    search_fields = ("title", "preview", "content")

    @admin.display(description="IMAGES")
    def image_variants(self, obj):
        uploaded = sum(bool(image) for image in (obj.card_image, obj.hero_image, obj.icon_image))
        return f"{uploaded} / 3"

    @admin.display(description="DATE", ordering="date")
    def post_date_24h(self, obj):
        return timezone.localtime(obj.date).strftime("%d %b %Y, %H:%M")


class AuthorAdminForm(forms.ModelForm):
    class Meta:
        model = Author
        fields = "__all__"

    def clean_profile_image(self):
        image = self.cleaned_data.get("profile_image")
        if image:
            validate_image_upload(image)
        return image


class AuthorAdmin(admin.ModelAdmin):
    form = AuthorAdminForm
    list_display = ("full_name", "email_addr", "photo_uploaded")
    search_fields = ("first_name", "last_name", "email_addr")
    fields = ("first_name", "last_name", "email_addr", "profile_image")

    @admin.display(description="AUTHOR")
    def full_name(self, obj):
        return obj.get_full_name()

    @admin.display(description="PHOTO", boolean=True)
    def photo_uploaded(self, obj):
        return bool(obj.profile_image)


class TopicFilter(admin.SimpleListFilter):
    title = "Topic"
    parameter_name = "topic"

    def lookups(self, request, model_admin):
        return Post.objects.order_by("title").values_list("id", "title")

    def queryset(self, request, queryset):
        if self.value():
            return queryset.filter(post_id=self.value())
        return queryset


class CommentAdmin(admin.ModelAdmin):
    list_display = ("post", "user_name", "comment_date_24h")
    list_filter = (TopicFilter, "comment_date")
    search_fields = ("user_name", "user_email", "comment_text", "post__title")

    @admin.display(description="COMMENT DATE", ordering="comment_date")
    def comment_date_24h(self, obj):
        return timezone.localtime(obj.comment_date).strftime("%d %b %Y, %H:%M")


admin.site.register(Post, PostAdmin)
admin.site.register(Author, AuthorAdmin)
admin.site.register(Tag)
admin.site.register(Comment, CommentAdmin)
