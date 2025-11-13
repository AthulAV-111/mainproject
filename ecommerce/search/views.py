from lib2to3.fixes.fix_input import context
from tkinter.font import names

from django.shortcuts import render

# Create your views here.
from django.views import View

from shop.models import Product

from django.db.models import Q

class SearchView(View):
    def get(self,request):
        query=request.GET['q']
        if query:
            p=Product.objects.filter(Q(name__icontains=query)|Q(price__icontains=query))

            context={'product':p}

        return render(request,'search.html',context)


