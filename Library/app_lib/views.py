from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from .models import Book, UserBook
from datetime import date


# ---------------- REGISTER ----------------
@never_cache
def register_view(request):
    if request.method == "POST":
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        User.objects.create_user(username=username, email=email, password=password)
        return redirect('login')

    return render(request, 'register.html')


# ---------------- LOGIN ----------------
@never_cache
def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('home')

    return render(request, 'login.html')


# ---------------- LOGOUT ----------------
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


# ---------------- HOME ----------------
@login_required(login_url='login')
@never_cache
def home(request):
    books = Book.objects.all()

    user_borrowed_books = UserBook.objects.filter(
        user=request.user,
        status='borrowed'
    ).values_list('book_id', flat=True)

    return render(request, 'home.html', {
        'books': books,
        'user_borrowed_books': user_borrowed_books
    })


# ---------------- ADD BOOK ----------------
@login_required(login_url='login')
def add_book(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        author = request.POST.get('author')
        description = request.POST.get('description')
        image = request.FILES.get('image')

        price = request.POST.get('price')
        rent = request.POST.get('rent_per_day')

        Book.objects.create(
            title=title,
            author=author,
            description=description,
            image=image,
            price=price,
            rent_per_day=rent
        )
        return redirect('home')

    return render(request, 'add_book.html')


# ---------------- BORROW ----------------
@login_required(login_url='login')
def borrow_book(request, id):
    book = get_object_or_404(Book, id=id)

    if book.is_available:
        UserBook.objects.create(
            user=request.user,
            book=book,
            status='borrowed'
        )
        book.is_available = False
        book.save()

    return redirect('home')


# ---------------- RETURN BOOK ----------------
@login_required(login_url='login')
def return_book(request, id):
    book = get_object_or_404(Book, id=id)

    user_book = UserBook.objects.filter(
        user=request.user,
        book=book,
        status='borrowed'
    ).first()

    if user_book:
        user_book.status = 'returned'   # ⚠️ make sure this exists in model
        user_book.returned_date = date.today()
        user_book.save()

        book.is_available = True
        book.save()

    return redirect('home')


# ---------------- PURCHASE ----------------
@login_required(login_url='login')
def purchase_book(request, id):
    book = get_object_or_404(Book, id=id)

    if book.is_available:
        UserBook.objects.create(
            user=request.user,
            book=book,
            status='purchased',
            price=book.price   # ✅ use actual book price
        )
        book.is_available = False
        book.save()

    return redirect('home')


# ---------------- UPDATE BOOK ----------------
def update_book(request, id):
    book = get_object_or_404(Book, id=id)
    if request.method == "POST":
        book.title = request.POST.get('title')
        book.author = request.POST.get('author')
        book.description = request.POST.get('description')
        book.price = request.POST.get('price')
        book.rent_per_day = request.POST.get('rent_per_day')
        if request.FILES.get('image'):
            book.image = request.FILES.get('image')
        book.save()
        return redirect('home')
    return render(request, 'update_book.html', {'book': book})


# ---------------- DELETE BOOK ----------------
@login_required(login_url='login')
def delete_book(request, id):
    book = get_object_or_404(Book, id=id)

    if request.method == "POST":
        book.delete()
        return redirect('home')

    return render(request, 'confirm_delete.html', {'book': book})


# ---------------- PROFILE ----------------
@login_required(login_url='login')
@never_cache
def profile(request):
    user_books = UserBook.objects.filter(user=request.user, status='borrowed')

    books_data = []
    for ub in user_books:
        days_borrowed = (date.today() - ub.borrowed_date).days
        rent_days = min(days_borrowed, 7)
        extra_days = max(0, days_borrowed - 7)

        rent = rent_days * ub.book.rent_per_day   # ✅ dynamic rent
        fine = extra_days * 20
        total = rent + fine

        books_data.append({
            'book': ub.book,
            'days': days_borrowed,
            'rent': rent,
            'fine': fine,
            'total': total
        })

    return render(request, 'profile.html', {'books_data': books_data})