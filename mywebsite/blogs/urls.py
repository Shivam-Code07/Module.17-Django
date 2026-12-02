from django.urls import path

from . import views


urlpatterns = [
    path("", views.home_page, name="home"),
    path("all-posts/", views.all_posts, name="blogpage"),
    path("authors/<int:author_id>/", views.author_profile, name="author_profile"),
    path("all-posts/<slug:blog>/", views.blog_posts, name="allposts"),
]
