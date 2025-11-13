
from cart.models import Cart


def count(request):

    try:
        t=0
        u=request.user
        c=Cart.objects.filter(user=u)

        for i in c:
            t+=i.quantity
        if t>100:
            t="99+"

    except:
        t=0

    return {'count':t}



