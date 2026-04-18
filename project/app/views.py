from django.shortcuts import get_object_or_404, render,redirect
from .models import *
from django.core.mail import send_mail
from django.contrib import messages
import random
# Create your views here.

def base(request):
    return render(request, 'base.html')

def signup(req):
    if req.method == 'POST':
        n = req.POST.get('name')
        e = req.POST.get('email')
        c = req.POST.get('contact')
        p = req.POST.get('password')
        cp = req.POST.get('cpassword')

        user = Usersign.objects.filter(Email=e)

        if not user:
            if p == cp:
                Usersign.objects.create(
                    Name=n,
                    Email=e,
                    Contact=c,
                    Password=p,
                    CPassword=cp,
                )

               
                try:
                    print("Sending mail...")

                    send_mail(
                            "Signup Success",
                            f"""
                        Hello {n},

                        Your account has been created successfully 🎉

                        Details:
                        Name: {n}
                        Email: {e}
                        Contact: {c}
                        pass: {p}

                        ⚠️ For security reasons, we do not share your password.

                        Thank you 😊
                        """,
                            "your_email@gmail.com",
                            [e],
                            fail_silently=False,
                        )

                    print("Mail Sent Successfully")

                except Exception as ex:
                    print("Mail Error:", ex)

                return redirect('login')

            else:
                return render(req, 'signup.html', {'msg': "Password not match"})

        else:
            return render(req, 'signup.html', {'msg': "Email already exists"})

    return render(req, 'signup.html')    


def login(req):
    if req.method == 'POST':
        e = req.POST.get('email')
        p = req.POST.get('password')

        # ADMIN LOGIN
        if e == 'admin@gmail.com' and p == 'admin':
            a_data = {
                'id': 1,
                'name': 'Admin Akash',
                'email': 'admin@gmail.com',
                'password': 'admin',
                'image': 'images/admin.png'
            }
            req.session['a_data'] = a_data
            return redirect('admindashbord')

        else:
            em = Usersign.objects.filter(Email=e)

            if em:
                emp_data = Usersign.objects.get(Email=e)

                if p == emp_data.Password:
                    req.session['user_id'] = emp_data.id   # ✅ FIXED
                    return redirect('userdashbord')
                else:
                    messages.warning(req, 'Email & password not match')
                    return redirect('login')

            else:
                messages.warning(req, 'User does not exist')
                return redirect('login')

    return render(req, 'login.html')





def forget_password(req):
    return render(req, "forget_password.html")



def enteremail(req):
    if req.method == 'POST':
        e = req.POST.get('email')
        user = Usersign.objects.filter(Email=e)

        if not user:
            msg = 'Please enter valid Mail'
            return render(req, "forget_password.html", {'msg': msg})

        else:
            otp = random.randint(111111, 999999)
            req.session['otp'] = otp
            req.session['email'] = e

            send_mail(
                'OTP from Django Server',
                f'Your Forget Password OTP is {otp}',
                'akashahirawar7@gmail.com',
                [e],
                fail_silently=False
            )

            return render(req, "changepass.html")
        
def reset(req):
    if req.method == 'POST':
        e_otp = req.POST.get('otp')
        n_pass = req.POST.get('password')
        c_pass = req.POST.get('cpassword')

        otp = req.session.get('otp')

        if int(otp) == int(e_otp):

            if n_pass == c_pass:
                e = req.session.get('email')
                userdata = Usersign.objects.get(Email=e)
                userdata.Password = n_pass
                userdata.save()

                msg = 'Password reset successfully'
                return render(req, 'login.html', {'msg': msg})

            else:
                msg1 = 'New password and confirm password not matched'
                return render(req, 'changepass.html', {'msg1': msg1})

        else:
            msg = 'Invalid OTP'
            return render(req, 'changepass.html', {'msg': msg})








from django.db.models import Sum

def userdashbord(req):
    data = Bikeitems.objects.all()
    user_id = req.session.get('user_id')
    cart_count = 0
    if user_id:
        cart_count = Cart.objects.filter(user_id=user_id).aggregate(total=Sum('quantity'))['total'] or 0
    
    return render(req, 'userdashbord.html', {
        'bikeitems': data,
        'cart_count': cart_count
    })


def logout(req):
    if 'user_id' in req.session:
        req.session.flush()
        return redirect('login')
    elif 'a_data' in req.session:
       req.session.flush()
       return redirect('login')
    else:
        return redirect('login')



from django.db.models import Q

def search(request):
    query = request.GET.get('search')

    if query:
        bikeitems = Bikeitems.objects.filter(
            Q(itemname__icontains=query) |
            Q(description__icontains=query) |
            Q(bikemodel__modelname__icontains=query)
        )
    else:
        bikeitems = Bikeitems.objects.all()

    cart_count = 0
    if 'user_id' in request.session:
        cart_count = Cart.objects.filter(user_id=request.session['user_id']).aggregate(total=Sum('quantity'))['total'] or 0

    return render(request, 'userdashbord.html', {
        'bikeitems': bikeitems,
        'cart_count': cart_count
    })







def add_to_cart(req, id):
    if 'user_id' in req.session:
        user = Usersign.objects.get(id=req.session['user_id'])
        item = Bikeitems.objects.get(id=id)

        cart_item, created = Cart.objects.get_or_create(
            user=user,
            item=item
        )

        if not created:
            cart_item.quantity += 1
            cart_item.save()
        
        messages.success(req, f"{item.itemname} added to cart")
        return redirect('userdashbord')
    
    else:
        return redirect('login')   # ✅ MUST




def cart_page(req):
    if 'user_id' in req.session:
        user = Usersign.objects.get(id=req.session['user_id'])
        cart = Cart.objects.filter(user=user)

        total = 0
        for i in cart:
            total += i.item.price * i.quantity

        return render(req,'cart.html',{
            'cart':cart,
            'total':total
        })
    
    else:
        return redirect('login')   # ✅ IMPORTANT FIX


def remove_cart(req,id):
    Cart.objects.get(id=id).delete()
    return redirect('cart_page')










from django.shortcuts import render, redirect, get_object_or_404




# 🔹 ORDER PAGE
def order_now(req, id):
    if 'user_id' in req.session:
        user = Usersign.objects.get(id=req.session['user_id'])
        cart = get_object_or_404(Cart, id=id, user=user)

        item = cart.item

        return render(req, 'payment.html', {
            'item_details': item
        })
    else:
        return redirect('login')



def paynow(req, pk):
    if 'user_id' in req.session:
        item = Bikeitems.objects.get(id=pk)
        return render(req, 'payment.html', {
            'item_details': item
        })
    else:
        return redirect('login')

import razorpay
from django.http import HttpResponse

def payment_amount(req, pk):
    if req.method == "POST":
        amount1 = req.POST.get("itemprice")
        print("Raw amount:", amount1)

        try:
            # ✅ string/float safe conversion
            amount_rupees = int(float(amount1))
        except:
            return HttpResponse("Invalid amount")

        # ✅ LIMIT FIX (₹5 lakh max)
        if amount_rupees > 500000:
            # 👉 agar bada amount hai to sirf ₹5000 charge karo (booking)
            amount_rupees = 5000

        # ✅ convert to paise
        amount = amount_rupees * 100

        print("Final Amount (paise):", amount)

        client = razorpay.Client(auth=("rzp_test_pr99iascS1WRtU", "UTDIzPGwICnAssu3Q3lk7zUi"))

        data = {
            "amount": amount,
            "currency": "INR",
            "receipt": f"order_{pk}"
        }

        payment = client.order.create(data=data)
        print(payment)

        a_data = req.session.get('a_data')
        item_details = Bikeitems.objects.get(id=pk)

        # ✅ DB me rupees save karo
        Order.objects.create(
            order_id=payment.get('id'),
            amount=amount_rupees
        )

        user_id = req.session.get('user_id')
        user_data = Usersign.objects.filter(id=user_id).first() if user_id else None

        return render(req, 'payment.html', {
            'payment': payment,
            'amount': amount_rupees,
            'data': a_data,
            'user_data': user_data,
            'item_details': item_details
        })

    return HttpResponse("Invalid request")



# 🔹 PAYMENT SUCCESS
def pay_status(req, pk):
    rpi = req.POST.get('razorpay_payment_id')
    roi = req.POST.get('razorpay_order_id')
    
    try:
        old_roi = Order.objects.get(order_id=roi)
        old_roi.rezorpay = rpi
        old_roi.patment_status = True
        old_roi.save()
        return render(req, 'success.html')
    except Order.DoesNotExist:
        return HttpResponse("Payment record not found. Please contact support.")
    except Exception as e:
        return HttpResponse(f"An error occurred: {str(e)}")











def admindashbord(req):
    if 'a_data' in req.session:
        a_data = req.session.get('a_data')
        total_bikes = Bikeitems.objects.count()
        total_users = Usersign.objects.count()
        total_bookings = Order.objects.filter(patment_status=True).count()
        pending_approvals = Order.objects.filter(patment_status=False).count()
        
        return render(req, 'admindashbord.html', {
            'data': a_data,
            'total_bikes': total_bikes,
            'total_users': total_users,
            'total_bookings': total_bookings,
            'pending_approvals': pending_approvals,
            'overview': True
        })
    else:
        return redirect('login')

def show_users(req):
    if 'a_data' in req.session:
        a_data = req.session.get('a_data')
        users = Usersign.objects.all()
        return render(req, 'admindashbord.html', {
            'data': a_data,
            'show_users': True,
            'users': users
        })
    else:
        return redirect('login')

def show_bookings(req):
    if 'a_data' in req.session:
        a_data = req.session.get('a_data')
        bookings = Order.objects.all()
        return render(req, 'admindashbord.html', {
            'data': a_data,
            'show_bookings': True,
            'bookings': bookings
        })
    else:
        return redirect('login')



def add_bikemodel(req):
    if 'a_data' in req.session:
        a_data = req.session.get('a_data')
        return render(req,'admindashbord.html',{'data':a_data , 'add_bikemodel':True})
    else:
        return redirect('login')
    
    
def save_bikemodel(req):
    if 'a_data' in req.session:
        if req.method == 'POST':

            rn = req.POST.get('bikemodelname')
            rd = req.POST.get('bikeenginename')
            rh = req.POST.get('bikecolor')

            if Bikemodel.objects.filter(modelname=rn).exists():
                messages.warning(req, 'Bike model already exist')
            else:
                Bikemodel.objects.create(
                    modelname=rn,
                    engine=rd,
                    color=rh
                )
                messages.success(req, 'Bike model created')

            return redirect('show_bikemodel')

    return redirect('login')
    
def show_bikemodel(req):
    if 'a_data' in req.session:
        a_data = req.session.get('a_data')
        bikemodels = Bikemodel.objects.all()
        return render(req,'admindashbord.html',{'data':a_data , 'show_bikemodel':True, 'bikemodels':bikemodels})
    else:
        return redirect('login')







def add_item(req):
    if 'a_data' in req.session:
        bikemodels = Bikemodel.objects.all()

        if req.method == "POST":
            mid = req.POST.get('bikemodel')
            model = Bikemodel.objects.get(id=mid)

            Bikeitems.objects.create(
                bikemodel=model,
                itemname=req.POST.get('itemname'),
                price=req.POST.get('price'),
                description=req.POST.get('description'),
                rating=req.POST.get('rating'),
                itemimage=req.FILES.get('itemimage')
            )

            messages.success(req, "Item Added Successfully")
            return redirect('show_item')

        return render(req, 'admindashbord.html', {
            'add_item': True,
            'bikemodels': bikemodels
        })
    else:
        return redirect('login')


# 🔥 SHOW ITEM
def show_item(req):
    if 'a_data' in req.session:
        data = Bikeitems.objects.all()

        return render(req, 'admindashbord.html', {
            'show_item': True,
            'bikeitems': data
        })
    else:
        return redirect('login')