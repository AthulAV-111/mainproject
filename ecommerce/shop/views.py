from lib2to3.fixes.fix_input import context

from django.shortcuts import render

# Create your views here.

from django.views import  View

from shop.models import Category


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





