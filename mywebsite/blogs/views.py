import hashlib
import logging

from django.conf import settings
from django.core.cache import cache
from django.shortcuts import get_object_or_404, render
from django.core.paginator import Paginator
from django.urls import reverse
from django.http import HttpResponseRedirect
from .models import Author, Post, Tag
from .forms import CommentForm


logger = logging.getLogger(__name__)


def comment_rate_limited(request, post_id):
    """Limit valid comment submissions per client without a third-party service."""
    client_id = request.META.get("REMOTE_ADDR", "unknown")
    key = f"comment-rate:{post_id}:{hashlib.sha256(client_id.encode()).hexdigest()}"
    try:
        count = cache.get(key, 0)
        if count >= settings.COMMENT_RATE_LIMIT_MAX:
            return True
        cache.set(key, count + 1, settings.COMMENT_RATE_LIMIT_SECONDS)
    except Exception:
        logger.warning("Comment rate-limit cache unavailable.")
    return False


def custom_404(request, exception):
    return render(request, "404.html", status=404)


def home_page(request):
    tag_id = request.GET.get("tag")
    posts = Post.objects.prefetch_related("tag").order_by("-date")
    active_tag = None

    if tag_id and tag_id.isdigit():
        active_tag = Tag.objects.filter(id=tag_id).first()
        posts = posts.filter(tag__id=tag_id).distinct()
    else:
        posts = posts[:6]

    tags = Tag.objects.order_by("caption")

    return render(request, "blogs/01_index.html", {
        "l_blogs": posts,
        "active_tag": active_tag,
        "tags": tags,
    })


def all_posts(request):
    tag_id = request.GET.get("tag")
    blog_list = Post.objects.prefetch_related("tag").order_by("-date")
    active_tag = None

    if tag_id and tag_id.isdigit():
        active_tag = Tag.objects.filter(id=tag_id).first()
        blog_list = blog_list.filter(tag__id=tag_id).distinct()

    tags = Tag.objects.order_by("caption")
    paginator = Paginator(blog_list, 9)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "blogs/02_blog_list.html", {
        "blogs": page_obj.object_list,
        "page_obj": page_obj,
        "result_count": paginator.count,
        "active_tag": active_tag,
        "tags": tags,
    })


def author_profile(request, author_id):
    author = get_object_or_404(Author, pk=author_id)
    posts = Post.objects.filter(author=author).order_by("-date")

    return render(request, "blogs/04_author_profile.html", {
        "author": author,
        "posts": posts,
        "post_count": posts.count(),
    })


def blog_posts(request, blog):
    post_data = get_object_or_404(Post, slug=blog)

    tag_caption = post_data.tag.all()
    all_comments = post_data.comments.all().order_by("-comment_date")

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            if comment_rate_limited(request, post_data.id):
                form.add_error(None, "Please wait a minute before submitting another comment.")
            else:
                comment = form.save(commit=False)
                comment.post = post_data
                comment.save()
                return HttpResponseRedirect(reverse("allposts", args=[blog]))
    else:
        form = CommentForm()

    return render(request, "blogs/03_posts.html", {
        "post": post_data,
        "tag": tag_caption,
        "comment_form": form,
        "comments": all_comments,
    })
