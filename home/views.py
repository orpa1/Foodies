from django.shortcuts import render, HttpResponse,redirect
from datetime import datetime
from home.models import Contact,Product,Category,Order,UpdateOrder
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from django.views import View
from math import ceil

from django.conf import settings
import random
import json
from django.views.decorators.csrf import  csrf_exempt



from .serializer import *
from rest_framework.views import APIView 
from rest_framework.response import Response   
from rest_framework import status
from .emails import *

from django.utils import timezone
from datetime import timedelta


from django.contrib.auth import get_user_model
User = get_user_model()

def verifyOTP(request):
    if request.method == "POST":
        email = request.POST.get('email')
        otp = request.POST.get('otp')

        try:
            user = User.objects.get(email=email)
            saved_otp = user.otp
        except User.DoesNotExist:
            messages.error(request, "User does not exist!")
            return redirect('home')

        if otp == saved_otp:
            user.is_verified = True
            user.otp = None  # clear OTP
            user.save()

            messages.success(request, "OTP verified successfully!")
            return redirect('home')
        else:
            messages.error(request, "Invalid OTP!")
            return render(request, 'verify_otp.html', {'email': email})

    return redirect('home')






def resendOTP(request):
    email = request.GET.get('email')
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        messages.error(request, "User not found")
        return redirect('home')

    send_otp_via_email(user.email)

    messages.success(request, "A new OTP has been sent to your email.")
    return render(request, 'verify_otp.html', {"email": user.email})


class RegisterAPI(APIView):

    def post(self, request):
        try:
            data = request.data
            serializer = UserSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                send_otp_via_email(serializer.data['email'])

                return Response({
                    'status': 200,
                    'message': 'registration successful, check email',
                    'data': serializer.data,
                }, status=status.HTTP_201_CREATED)   


            return Response({
                'status': 400,
                'message': 'something went wrong',
                'data': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)   







        except Exception as e:
            return Response({
                'status': 500,
                'message': 'Internal Server Error',
                'error': str(e),
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)   






# Create your views here.
def index(request):
    if 'cart' not in request.session:
        request.session['cart'] = {}

    cart = request.session.get('cart')
    return render(request, 'index.html', {'cart': cart})




def about(request):
    return render(request,'about.html')

class Menu(View):
    def post(self,request):
        product=request.POST.get('product')
        remove=request.POST.get('remove')
        cart=request.session.get('cart')
        
        if cart:
            quantity=cart.get(product)
            if quantity:
                if remove:
                    if quantity==1:
                       cart.pop(product)
                    else:
                        cart[product]= quantity-1
                else:
                    cart[product]= quantity+1
            else:
                cart[product]=1
            
        else:
            cart={}
            cart[product]=1
        request.session['cart']=cart
        print(request.session['cart'])
        # print(product)
        return redirect('menu')
        
    def get(self,request):
        cart=request.session.get('cart')
        if not cart:
            request.session.cart={}
        products = Product.get_all_products()
        categories = Category.get_all_categories()
        cart = request.session.get('cart', {})


    
        data = {
        'products': products,
        'categories': categories,
        'cart': cart,
        }
        return render(request, 'menu.html', data)
    
        
def search(request):
    query = request.GET.get('search')  
    products = Product.objects.filter(name__icontains=query) 
    categories = Category.objects.filter(product__in=products).distinct()
    cart = request.session.get('cart', {})
    from_search = True
    data = {
        'products': products,
        'categories': categories,
        'cart': cart,
        'from_search': from_search,
        }
    return render(request, 'menu.html', data)
        




def contact(request):
    if request.method=="POST":
        name=request.POST.get('name')
        email=request.POST.get('email')
        phone=request.POST.get('phone')
        desc=request.POST.get('desc')
        date=datetime.today()
        contact=Contact(name=name,email=email,phone=phone,desc=desc,date=date)
        contact.save()
        messages.success(request, "Your message has been sent successfully!")


    return render(request,'contact.html')
   

def handleSignUp(request):
    if request.method == "POST":
        username = request.POST.get('username')
        fname = request.POST.get('fname')
        lname = request.POST.get('lname')
        email = request.POST.get('email')
        pass1 = request.POST.get('pass1')
        pass2 = request.POST.get('pass2')

        # check for errors
        if len(username) > 10:
            messages.error(request, "Username must be under 10 characters")
            return redirect('home')
        if not username.isalnum():
            messages.error(request, "Username should only contain letters and numbers")
            return redirect('home')
        if pass1 != pass2:
            messages.error(request, "Passwords do not match")
            return redirect('home')
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email is already registered")
            return redirect('home')
        
        data = {
            'username': username,
            'first_name': fname,
            'last_name': lname,
            'email': email,
            'password': pass1
        }

        serializer = UserSerializer(data=data)
        if serializer.is_valid():
            user = serializer.save()  # password is hashed now
            send_otp_via_email(user.email)  # send OTP

            return render(request, 'verify_otp.html', {"email": user.email})
        else:
            error_message = list(serializer.errors.values())[0][0]
            messages.error(request, error_message)
            return redirect('home')

    return render(request, 'base.html')





def handlelogin(request):
    if request.method == "POST":
        # get the post parameters
        email = request.POST.get('loginusername')  # assuming the input name is loginusername
        password = request.POST.get('loginpass')

        # Authenticate using email
        user = authenticate(request, email=email, password=password)

        if user is not None:
            



            if user.is_verified:
                login(request, user)
                messages.success(request, "Successfully logged in.")
                return redirect('home')
            else:

                send_otp_via_email(user.email)
                messages.error(request, "Your account is not verified. Please check your email for OTP.")

                
                return render(request, 'verify_otp.html', {"email": user.email})                
                
        else:
            messages.error(request, "Invalid email or password. Please try again.")
            return redirect('home')

    return HttpResponse('404 - Not Found')


    
def handlelogout(request):
    
    logout(request)
    messages.success(request, "Successfully logged out")
    return redirect('home')
def cart(request):
    ids=list(request.session.get('cart').keys())
    products=Product.get_products_by_id(ids)
    # print(products)
    return render(request,'cart.html',{'products':products})
    
def checkout(request):
    if request.method == "POST":
        cart = request.session.get('cart', {})
        ids = list(cart.keys())
        products = Product.get_products_by_id(ids)

        items = []
        total_amount = 0

        for product in products:
            product_id = str(product.id)
            quantity = cart.get(product_id, 0)
            if quantity > 0:
                item_total = product.price * quantity
                total_amount += item_total
                items.append({
                    'name': product.name,
                    'quantity': quantity,
                    'price': product.price
                })

        items_json = json.dumps(items)
        amount = total_amount

        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        address1 = request.POST.get('address1', '')
        city = request.POST.get('city', '')

        order = Order(
            items=items_json,
            name=name,
            amount=amount,
            email=email,
            phone=phone,
            address=address1,
            city=city
        )
        order.save()

        update = UpdateOrder(items=items_json,name=name,email=email,order_id=order.order_id, update_desc="Pending")
        update.save()
        request.session['cart'] = {}

        messages.success(request, "Your order is pending. Check your profile to track updates.")


        return render(request, 'index.html')
    





def myprofile(request):
    if not request.user.is_authenticated:
        messages.warning(request, "Login & Try Again")
        return redirect('/auth/login')

    user_email = request.user.email
    orders = Order.objects.filter(email=user_email)

    items_with_status = []

    for order in orders:
        status = UpdateOrder.objects.filter(order_id=order.order_id)
        # Parse the JSON string to Python list if needed
        try:
            order_items = json.loads(order.items)  # if order.items is a JSON string
        except Exception:
            order_items = []  # fallback empty list

        items_with_status.append({
            'order': order,
            'status': status,
            'order_items': order_items,  # pass parsed items here
        })

    return render(request, 'profile.html', {
        'items_with_status': items_with_status
    })




 
