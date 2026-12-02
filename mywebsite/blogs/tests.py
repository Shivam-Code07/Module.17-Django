from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Author, Comment, Post, Tag


class BlogViewsTests(TestCase):
    def setUp(self):
        cache.clear()
        self.author = Author.objects.create(
            first_name="Test", last_name="Author", email_addr="author@example.com"
        )
        self.python = Tag.objects.create(caption="Python")
        self.django = Tag.objects.create(caption="Django")
        self.post = Post.objects.create(
            title="Python testing", slug="python-testing", preview="A test post.",
            content="Test content.", author=self.author,
        )
        self.post.tag.add(self.python)
        self.other_post = Post.objects.create(
            title="Django testing", slug="django-testing", preview="Another test post.",
            content="More content.", author=self.author,
        )
        self.other_post.tag.add(self.django)

    def test_home_and_all_posts_load(self):
        self.assertContains(self.client.get(reverse("home")), self.post.title)
        self.assertContains(self.client.get(reverse("blogpage")), self.other_post.title)

    def test_topic_filter_only_returns_matching_posts(self):
        response = self.client.get(reverse("blogpage"), {"tag": self.python.id})
        self.assertContains(response, self.post.title)
        self.assertNotContains(response, self.other_post.title)

    def test_valid_comment_creates_comment_and_redirects(self):
        response = self.client.post(reverse("allposts", args=[self.post.slug]), {
            "user_name": "Visitor",
            "user_email": "visitor@example.com",
            "comment_text": "Helpful post.",
        })
        self.assertRedirects(response, reverse("allposts", args=[self.post.slug]))
        self.assertEqual(Comment.objects.filter(post=self.post).count(), 1)

    def test_invalid_comment_is_not_saved(self):
        response = self.client.post(reverse("allposts", args=[self.post.slug]), {
            "user_name": "Visitor",
            "user_email": "not-an-email",
            "comment_text": "Helpful post.",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Comment.objects.count(), 0)

    @override_settings(COMMENT_RATE_LIMIT_MAX=1, COMMENT_RATE_LIMIT_SECONDS=60)
    def test_repeated_comment_is_rate_limited(self):
        data = {
            "user_name": "Visitor", "user_email": "visitor@example.com", "comment_text": "Hi"
        }
        self.client.post(reverse("allposts", args=[self.post.slug]), data)
        response = self.client.post(reverse("allposts", args=[self.post.slug]), data)
        self.assertContains(response, "Please wait a minute")
        self.assertEqual(Comment.objects.filter(post=self.post).count(), 1)

    @override_settings(DEBUG=False, ALLOWED_HOSTS=["testserver"])
    def test_missing_post_uses_custom_404_page(self):
        response = self.client.get(reverse("allposts", args=["not-found"]))
        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "Page not found", status_code=404)
