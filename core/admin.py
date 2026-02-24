from django.contrib import admin
from .models import Client, PriceCategory, PriceSubCategory, PriceItem, Order, OrderItem

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("name", "client_type", "phone", "discount_percent")
    search_fields = ("name", "phone", "inn")
    list_filter = ("client_type",)

@admin.register(PriceCategory)
class PriceCategoryAdmin(admin.ModelAdmin):
    search_fields = ("name",)

@admin.register(PriceSubCategory)
class PriceSubCategoryAdmin(admin.ModelAdmin):
    list_display = ("category", "name")
    search_fields = ("name",)
    list_filter = ("category",)

@admin.register(PriceItem)
class PriceItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "subcategory", "price", "is_active")
    search_fields = ("name",)
    list_filter = ("category", "subcategory", "is_active")

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "client", "received_at", "due_date", "work_status", "created_at")
    list_filter = ("work_status", "received_at")
    search_fields = ("id", "client__name", "client__phone")
    inlines = [OrderItemInline]