from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('home/', views.home, name='home'),
    path('profile/', views.profile, name='profile'),
    path('logout/', views.logout_view, name='logout'),
    path('add-book/', views.add_book, name='add_book'),
    path('borrow/<int:id>/', views.borrow_book, name='borrow_book'),
    path('return/<int:id>/', views.return_book, name='return_book'),
    path('purchase/<int:id>/', views.purchase_book, name='purchase_book'),
    path('update/<int:id>/', views.update_book, name='update_book'),
    path('delete/<int:id>/', views.delete_book, name='delete_book'),
]