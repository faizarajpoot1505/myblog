from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from accounts.models import CustomUser
from accounts.forms import CustomUserCreationForm

from .models import Post, Comment
from .forms import PostForm, CommentForm, SignupForm


# POST LIST (HOME PAGE)

def post_list(request):
    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'blog/post_list.html', {'posts': posts})


# POST DETAIL + COMMENTS

def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug)

    session_key = f"liked_post_{post.id}"
    liked = request.session.get(session_key, False)

    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            user, created = CustomUser.objects.get_or_create(username='anonymous')
            comment = form.save(commit=False)
            comment.post = post
            comment.author = user
            comment.save()
            return redirect('post_detail', slug=post.slug)
    else:
        form = CommentForm()

    return render(
        request,
        'blog/post_detail.html',
        {
            'post': post,
            'form': form,
            'liked': liked
        }
    )


# CREATE POST

def post_create(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            user, created = CustomUser.objects.get_or_create(username='anonymous')
            post.author = user
            post.save()
            return redirect('post_list')
    else:
        form = PostForm()

    return render(request, 'blog/post_create.html', {'form': form})

# SIGNUP

def signup(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('post_list')
    else:
        form = CustomUserCreationForm()

    return render(request, 'blog/signup.html', {'form': form})

def like_post(request, slug):
    post = get_object_or_404(Post, slug=slug)

    session_key = f"liked_post_{post.id}"

    if request.session.get(session_key):
        request.session[session_key] = False
    else:
        request.session[session_key] = True

    return redirect('post_detail', slug=slug)


def add_comment(request, post_id):
    post = get_object_or_404(Post, id=post_id)

    if request.method == 'POST':
        user, created = CustomUser.objects.get_or_create(username='anonymous')
        Comment.objects.create(
            post=post,
            author=user,
            content=request.POST.get('content')
        )
        return redirect('post_detail', slug=post.slug)

    return render(request, 'blog/add_comment.html', {'post': post})
