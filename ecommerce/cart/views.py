from itertools import product
from lib2to3.fixes.fix_input import context

from django.contrib.auth import login
from django.db.transaction import commit
from django.shortcuts import render,redirect

# Create your views here.
from django.views import View

from cart.models import Cart

from django.contrib import messages
from razorpay import Client

from shop.models import Product

from cart.forms import OrderForm

import razorpay
from urllib3 import request

from cart.models import Order

from cart.models import Order_items

import uuid

class AddtoCart(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        u=request.user
        try:
            c=Cart.objects.get(user=u,product=p)  #checks whether the product already placed by the current
            c.quantity+=1                          #current user or checks whether the product is there
            c.save()                                #in the cart table if yes increment the quantity by 1

        except:
            c=Cart.objects.create(user=u,product=p,quantity=1) #else creates a new cart record inside cart table
            c.save()

        return redirect('cart:cartview')


class Cartview(View):
    def get(self,request):
        u=request.user
        c=Cart.objects.filter(user=u)#filters the cart items selected by the user
        #to find the total price
        total=0
        for i in c:
            total+=i.product.price*i.quantity

        context={'cart':c,'total':total}
        return render(request,'cart.html',context)




class Minuscart(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        u=request.user
        try:
            c=Cart.objects.get(user=u,product=p)
            if c.quantity>1:
                c.quantity-=1
                c.save()
            else:
                c.delete()

        except:
            pass

        return redirect('cart:cartview')

class Deletecart(View):
    def get(self, request, i):
        p = Product.objects.get(id=i)
        u = request.user
        try:
            c = Cart.objects.get(user=u, product=p)
            c.delete()

        except:
            pass

        return redirect('cart:cartview')


def checkstock(c):
    stock=True
    for i in c:
        if i.product.stock<i.quantity:
            stock = False
            break
    else:
        stock = True
    return stock

class Checkout(View):

    def post(self,request):
        print(request.POST)
        form_instance=OrderForm(request.POST)
        if form_instance.is_valid():
            o=form_instance.save(commit=False)
            u=request.user #currentuser
            o.user=u

            c=Cart.objects.filter(user=u)
            total=0
            for i in c:
                total+=i.product.price*i.quantity  #i.subtotal

            o.amount=total
            o.save()
            if(o.payment_method=="online"):

                #Razorpay client connection
                client=razorpay.Client(auth=('rzp_test_RckzVycajnqIw0','wes1euEpMKifX4QVTqevSU6J'))  #('key id','key secret')
                print(client)

                #place oreder
                response_payement=client.order.create(dict(amount=total*100,currency='INR'))
                print(response_payement)

                id=response_payement['id']
                o.order_id=id
                o.save()
                context={'payment':response_payement}
                return render(request, 'payment.html', context)

            else:
                # order
                o.is_ordered = True  # after successful completion of order
                uid=uuid.uuid4().hex[:14]
                id='order_COD'+uid #manually creates order id for cod using uuid module
                o.order_id=id
                o.save()

                # order_items
                for i in c:
                    items = Order_items.objects.create(order=o, product=i.product, quantity=i.quantity)
                    items.save()

                    items.product.stock -= items.quantity  # to reduct the stock quantity
                    items.product.save()

                # cart_delete
                c.delete()
                return render(request, 'payment.html')


    def get(self,request):
        u=request.user
        c=Cart.objects.filter(user=u)
        stock=checkstock(c)
        if stock:
            form_instance = OrderForm()
            context = {'form':form_instance}
            return render(request, 'checkout.html', context)
        else:
            messages.error(request, "cannot place your order")
            return render(request, 'checkout.html')


#after payment completion razorpay redirects into payment_success
#csrf_exempt


from django.contrib.auth.models import User
from django.contrib.auth import login

from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
@method_decorator(csrf_exempt,name="dispatch")
class Payement_success(View):
    def post(self,request,i):#i represents the username
        print(i)
        #to add user into current session again
        u=User.objects.get(username=i)
        login(request,u)#add the user object u into session

        response=request.POST #after payment razorpay sends payment details to success view as response
        print(response)
        id=response['razorpay_order_id']
        print(id)
        #order
        order=Order.objects.get(order_id=id)
        order.is_ordered=True#after successful completion of order
        order.save()

        #order_items
        c=Cart.objects.filter(user=u)
        for i in c:
            o=Order_items.objects.create(order=order,product=i.product,quantity=i.quantity)
            o.save()

            o.product.stock-=o.quantity #to reduct the stock quantity
            o.product.save()

        #cart_delete
        c.delete()


        return render(request,'payment_success.html')


class YourOrders(View):
    def get(self,request):
        u=request.user
        o=Order.objects.filter(user=u,is_ordered=True)
        context={'orders':o}

        return render(request,'yourorders.html',context)





