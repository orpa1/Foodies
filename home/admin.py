from django.contrib import admin
from home.models import Contact
from home.models import Product,Order,UpdateOrder
from home.models import Category
from .models import *

class AdminProduct(admin.ModelAdmin):
    list_display=['name','price','category']

class AdminCategory(admin.ModelAdmin):
    list_display=['name']

# Register your models here.
admin.site.register(User)
admin.site.register(Contact)
admin.site.register(Order)
admin.site.register(UpdateOrder)
admin.site.register(Product,AdminProduct)
admin.site.register(Category,AdminCategory)
