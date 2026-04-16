from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)  
    image = models.ImageField(upload_to='books/', blank=True, null=True) 
    
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)   # ✅ NEW (actual price)
    rent_per_day = models.IntegerField(default=10)                          # ✅ NEW (rent)
    
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.title


class UserBook(models.Model):
    STATUS_CHOICES = (
        ('borrowed', 'Borrowed'),
        ('returned', 'Returned'),
        ('purchased', 'Purchased'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES)

    price = models.IntegerField(default=0)  # purchase price

    borrowed_date = models.DateField(default=timezone.now)
    returned_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.book.title}"