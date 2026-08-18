from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth import authenticate, login, logout
from django.utils import timezone
from django.db.models import Count
from datetime import timedelta, date

from .models import User, GroceryItem, WastedGroceryItem, WastedItem


# ---------------- REGISTER ----------------
def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        User.objects.create(
            username=username,
            email=email,
            password=make_password(password)
        )
        messages.success(request, "Registration successful!")
        return redirect("login")

    return render(request, "register.html")


# ---------------- LOGIN ----------------
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = User.objects.get(username=username)
            if check_password(password, user.password):
                messages.success(request, "Login successfully!")
                return redirect('profile')
            else:
                messages.error(request, "Invalid password.")
        except User.DoesNotExist:
            messages.error(request, "User not found.")

    return render(request, 'login.html')


# ---------------- DASHBOARD ----------------
def dashboard(request):
    if not request.session.get('user_id'):
        return redirect('login')
    return render(request, 'dashboard.html')


# ---------------- LOGOUT ----------------
def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect('login')


# ---------------- ADD ITEM ----------------
def add_item(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        category = request.POST.get('category')
        quantity = int(request.POST.get('quantity'))
        purchase = request.POST.get('purchase')
        expiry = request.POST.get('expiry')
        supplier = request.POST.get('supplier')
        mrp = float(request.POST.get('mrp'))
        price = float(request.POST.get('price'))

        GroceryItem.objects.create(
            name=name,
            category=category,
            quantity=quantity,
            purchase=purchase,
            expiry=expiry,
            supplier=supplier,
            mrp=mrp,
            price=price
        )
        return redirect('add_item')

    return render(request, 'add_item.html')



# ---------------- VIEW ITEM ----------------
def view_item(request):
    query = request.GET.get("q")
    items = GroceryItem.objects.all()
    if query:
        items = items.filter(name__icontains=query)
    return render(request, 'view_item.html', {'items': items, 'query': query})


# ---------------- EDIT ITEM ----------------
def edit_item(request, item_id):
    item = get_object_or_404(GroceryItem, id=item_id)
    if request.method == "POST":
        item.name = request.POST["name"]
        item.category = request.POST["category"]
        item.quantity = request.POST["quantity"]
        item.purchase = request.POST["purchase"]
        item.expiry = request.POST["expiry"]
        item.supplier = request.POST["supplier"]
        item.save()
        return redirect("view_item")
    return render(request, "edit_item.html", {"item": item})


# ---------------- DELETE ITEM ----------------
def delete_item(request, item_id):
    item = get_object_or_404(GroceryItem, id=item_id)
    WastedGroceryItem.objects.create(
        name=item.name,
        quantity=item.quantity,
        reason="manual",
        waste_date=timezone.now()
    )
    item.delete()
    return redirect('view_item')


# ---------------- EXPIRING SOON ----------------
def expiring_soon(request):
    today = timezone.now().date()
    soon = today + timedelta(days=2)
    items = GroceryItem.objects.all().order_by("expiry")

    return render(request, "expiring_soon.html", {
        "items": items,
        "today": today,
        "soon": soon
    })


# ---------------- MARK WASTED ----------------
def mark_wasted(request, item_id):
    item = get_object_or_404(GroceryItem, id=item_id)
    WastedGroceryItem.objects.create(
        name=item.name,
        quantity=item.quantity,
        reason="expired",
        waste_date=timezone.now()
    )
    item.delete()
    return redirect('waste_log')


# ---------------- WASTE LOG ----------------
def waste_log(request):
    wasted_items = WastedGroceryItem.objects.all().order_by('-waste_date')
    return render(request, 'waste_log.html', {'wasted_items': wasted_items})


# ---------------- PROFILE (with expiring + categories) ----------------
def profile(request):
    today = date.today()
    three_days = today + timedelta(days=3)

    expiring_count = GroceryItem.objects.filter(
        expiry__lte=three_days,
        expiry__gte=today
    ).count()

    category_counts = GroceryItem.objects.values("category").annotate(total=Count("id"))

    return render(request, "profile.html", {
        "expiring_count": expiring_count,
        "category_counts": category_counts,
    })


# ---------------- INVENTORY PAGE ----------------
def inventory_page(request):
    category_counts = GroceryItem.objects.values("category").annotate(total=Count("id"))
    return render(request, "inventory_page.html", {
        "category_counts": category_counts,
    })


from django.db.models import Sum

# ---------------- SAVINGS PAGE ----------------


from django.db.models import F, Sum, ExpressionWrapper, DecimalField

def profit_loss(request):
    # Profit: (mrp - price) * quantity for sold items
    profit_expr = ExpressionWrapper(
        (F('mrp') - F('price')) * F('quantity'),
        output_field=DecimalField(max_digits=12, decimal_places=2)
    )
    profits = GroceryItem.objects.aggregate(total_profit=Sum(profit_expr))["total_profit"] or 0

    # Loss: price * quantity for wasted items
    loss_expr = ExpressionWrapper(
        F('price') * F('quantity'),
        output_field=DecimalField(max_digits=12, decimal_places=2)
    )
    losses = WastedGroceryItem.objects.aggregate(total_loss=Sum(loss_expr))["total_loss"] or 0

    # Category-wise profit
    category_profit = GroceryItem.objects.values("category").annotate(
        category_profit=Sum(profit_expr)
    )

    return render(request, "profit_loss.html", {
        "profits": profits,
        "losses": losses,
        "category_profit": category_profit,
    })

from django.shortcuts import render

def index(request):
    return render(request, 'index.html')