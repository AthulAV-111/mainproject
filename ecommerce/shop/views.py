from lib2to3.fixes.fix_input import context

from django.shortcuts import render, redirect

from django.contrib.auth import login,logout

# Create your views here.

from django.views import  View

from shop.models import Category

from shop.models import Product

from shop.forms import SignupForm

from shop.forms import LoginForm

from shop.forms import CategoryForm, ProductForm

from shop.forms import StockForm


class Categoryview(View):
    def get(self,request):
        c=Category.objects.all()
        context={'categories':c}
        return render(request,'categories.html',context)



class Productview(View):
    def get(self,request,i):
        c=Category.objects.get(id=i)
        context={'category':c}
        return render(request, 'products.html',context)




class ProductDetailView(View):
    def get(self,request,i):
        p=Product.objects.get(id=i)
        context={'product':p}

        return render(request, 'productdetail.html',context)


class Adminhome(View):
    def get(self,request):
        return render(request,'adminhome.html')


class Register(View):
    def get(self,request):
        form_instance=SignupForm()
        context={'form':form_instance}
        return render(request, 'register.html',context)

    def post(self,request):
        form_instance=SignupForm(request.POST)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:login')
        else:
            print("error")
            return render(request, 'register.html',{'form':form_instance})



from django.contrib.auth import authenticate



class Userlogin(View):
    def get(self, request):
        form_instance=LoginForm()
        context={'form':form_instance}

        return render(request, 'login.html',context)

    def post(self,request):
        form_instance=LoginForm(request.POST)
        if form_instance.is_valid():
            u = form_instance.cleaned_data['username']
            p = form_instance.cleaned_data['password']
            user = authenticate(username=u, password=p)


        if user and user.is_superuser == True:
            login(request,user)
            return redirect('shop:adminhome')
        else:
            login(request, user)
            return redirect('shop:categories')


class Userlogout(View):
    def get(self,request):
        logout(request)
        return redirect('shop:login')



class AddCategory(View):
    def get(self,request):
        form_instance=CategoryForm()
        context={'form':form_instance}
        return render(request,'addcategory.html',context)

    def post(self,request):
        form_instance=CategoryForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')
        else:
            print("error")
            return render(request, 'addcategory.html', {'form': form_instance})





class AddProducts(View):
    def get(self,request):
        form_instance = ProductForm()
        context = {'form': form_instance}
        return render(request,'addproducts.html',context)

    def post(self,request):
        form_instance=ProductForm(request.POST,request.FILES)
        if form_instance.is_valid():
            form_instance.save()
            return redirect('shop:categories')


class AddStock(View):
    def get(self,request,i):
        s=Product.objects.get(id=i)
        form_instance=StockForm(instance=s)

        context={'form':form_instance}
        return render(request,'addstock.html',context)

    def post(self,request,i):
       p=Product.objects.get(id=i)
       form_instance=StockForm(request.POST,instance=p)
       if form_instance.is_valid():
           form_instance.save()
           return redirect('shop:categories')







