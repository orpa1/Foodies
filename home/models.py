from django.db import models
from django.contrib.auth.models import AbstractUser

from django.utils import timezone



from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid
from .manager import UserManager










# ------------------- Custom User Model -------------------
class User(AbstractUser):
    # username = None  # Remove username field
    # email = models.EmailField(unique=True)
    # is_verified = models.BooleanField(default=False)
    # otp = models.CharField(max_length=6, null=True, blank=True)
    email = models.EmailField(unique=True)
    is_verified = models.BooleanField(default=False)
    otp = models.CharField(max_length=6, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    USERNAME_FIELD = 'email'      
    REQUIRED_FIELDS = [] 

    objects = UserManager()

    def name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return self.email
















# Create your models here.
class Contact(models.Model):
    name=models.CharField(max_length=50)
    email=models.CharField(max_length=50)
    phone=models.CharField(max_length=11)
    desc=models.TextField()
    date=models.DateField()
    def __str__(self):
        return self.name
    
class Category(models.Model):
    name=models.CharField(max_length=20)
    def __str__(self):
        return self.name
    @staticmethod
    def get_all_categories():
        return Category.objects.all()
    
class Product(models.Model):
    name=models.CharField(max_length=50)
    price=models.IntegerField(default=0)
    category = models.ForeignKey(Category, on_delete=models.CASCADE,default=1)
    description=models.CharField(max_length=200,default='Fresh',null=True,blank=True)
    image=models.ImageField(upload_to='uploads/products/')

    @staticmethod
    def get_products_by_id(ids):
        return Product.objects.filter(id__in=ids)

    @staticmethod
    def get_all_products():
        return Product.objects.all()
    

# class Order(models.Model):
#     order_id = models.AutoField(primary_key=True)

#     name = models.CharField(max_length=90)  # From fullname
#     email = models.CharField(max_length=111)
#     phone = models.CharField(max_length=20)
#     address = models.CharField(max_length=255)
#     note = models.TextField(blank=True)  # Optional field
#     order_date = models.DateTimeField(auto_now_add=True)
#     def __str__(self):
#         return self.name


class Order(models.Model):
    order_id = models.AutoField(primary_key=True)
    items=  models.CharField(max_length=5000,default='N/A')
    amount = models.IntegerField(default=0)
    name = models.CharField(max_length=90)
    email = models.CharField(max_length=90)
    address = models.CharField(max_length=200, default='N/A')
    city = models.CharField(max_length=100, default='N/A')
  

    phone = models.CharField(max_length=100,default="")
    order_date = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"Order {self.order_id} - {self.name}"


# class UpdateOrder(models.Model):
#     update_id = models.AutoField(primary_key=True)
#     order_id = models.IntegerField(default="")
#     update_desc = models.CharField(max_length=5000)
#     delivered=models.BooleanField(default=False)
#     timestamp = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return self.update_desc[0:7] + "..."

class UpdateOrder(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('PLACED', 'Order has been placed'),
        ('PREPARING', 'Preparing'),
        ('ONTHEWAY', 'On the way'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]
    name = models.CharField(max_length=90,default='N/A')
    email = models.CharField(max_length=90, default='N/A')
    items=  models.CharField(max_length=5000,default='N/A')
    update_id = models.AutoField(primary_key=True)

    order_id = models.IntegerField(default="")

    update_desc = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    timestamp = models.DateTimeField(auto_now_add=True)
    

    def __str__(self):
        return f"Order {self.order_id} - {self.get_update_desc_display()}"

