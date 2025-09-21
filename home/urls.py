from django.contrib import admin
from django.urls import path
from home import views

urlpatterns = [
    path('register/', views.RegisterAPI.as_view()),
    path("",views.index,name='home'),
    path("about",views.about,name='about'),
    path("search",views.search,name='search'),
    path("menu", views.Menu.as_view(), name='menu'),
    path("contact",views.contact,name='contact'),
    
    path("signup",views.handleSignUp,name='signup'),
    path("login",views.handlelogin,name='handlelogin'),
    path("logout",views.handlelogout,name='handlelogout'),
    path("myprofile",views.myprofile,name='myprofile'),
    path("cart",views.cart,name='cart'),
    path("checkout",views.checkout,name='checkout'),
    
    path('verify-otp/', views.verifyOTP, name='verify-otp'),
   
    path('resend-otp/', views.resendOTP, name='resend-otp'),
    
   
   
]
