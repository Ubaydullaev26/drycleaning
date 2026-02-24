from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q, Sum
from django.http import HttpResponseBadRequest
from .models import Client, PriceItem, Order
from .forms import ClientForm, OrderCreateForm

def dashboard(request):
    return redirect("core:order_list")

def client_list(request):
    q = request.GET.get("q", "").strip()
    qs = Client.objects.all().order_by("-id")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(phone__icontains=q) | Q(inn__icontains=q))
    return render(request, "core/client_list.html", {"clients": qs, "q": q})

def client_create(request):
    if request.method == "POST":
        form = ClientForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("core:client_list")
    else:
        form = ClientForm()
    return render(request, "core/client_form.html", {"form": form})

def price_list(request):
    q = request.GET.get("q", "").strip()
    cat = request.GET.get("cat", "").strip()

    qs = PriceItem.objects.select_related("category", "subcategory").filter(is_active=True).order_by("category__name", "subcategory__name", "name")
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(subcategory__name__icontains=q) | Q(category__name__icontains=q))
    if cat:
        qs = qs.filter(category__id=cat)

    categories = PriceItem.objects.values("category__id", "category__name").distinct().order_by("category__name")
    return render(request, "core/price_list.html", {"items": qs, "q": q, "categories": categories, "cat": cat})

def order_list(request):
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()

    qs = Order.objects.select_related("client").order_by("-id")
    if q:
        qs = qs.filter(Q(client__name__icontains=q) | Q(client__phone__icontains=q) | Q(id__icontains=q))
    if status:
        qs = qs.filter(work_status=status)

    # сумма заказа (через items)
    qs = qs.annotate(total=Sum("items__line_total"))

    return render(request, "core/order_list.html", {"orders": qs, "q": q, "status": status})

def order_create(request):
    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save()
            return redirect("core:order_detail", pk=order.pk)
    else:
        form = OrderCreateForm()
    return render(request, "core/order_form.html", {"form": form})

def order_detail(request, pk):
    order = get_object_or_404(Order.objects.select_related("client").prefetch_related("items__price_item"), pk=pk)
    total = sum([i.line_total for i in order.items.all()])
    # базовая скидка клиента + доп скидка заказа
    discount = min(100, (order.client.discount_percent or 0) + (order.extra_discount_percent or 0))
    total_after = total * (100 - discount) / 100
    return render(request, "core/order_detail.html", {
        "order": order,
        "total": total,
        "discount": discount,
        "total_after": total_after,
    })

def order_set_status(request, pk):
    if request.method != "POST":
        return HttpResponseBadRequest("POST only")
    order = get_object_or_404(Order, pk=pk)
    new_status = request.POST.get("work_status")
    allowed = {c[0] for c in Order.WorkStatus.choices}
    if new_status not in allowed:
        return HttpResponseBadRequest("Bad status")
    order.work_status = new_status
    order.save()
    return redirect("core:order_detail", pk=order.pk)