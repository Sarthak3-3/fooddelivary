from django.contrib import admin
from .models import Category, Coupon, FoodItem, Order, OrderItem, Profile, Restaurant, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "restaurant", "price", "rating", "is_available")
    list_filter = ("category", "restaurant", "is_available")
    search_fields = ("name", "description")


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "address", "phone", "rating", "is_open")
    list_filter = ("is_open",)
    search_fields = ("name", "address", "phone")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("food_name", "price", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "total_amount", "payment_method", "status", "created_at")
    list_filter = ("status", "payment_method", "created_at")
    search_fields = ("user__username", "full_name", "phone")
    inlines = [OrderItemInline]


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_percent", "active")
    list_filter = ("active",)


admin.site.register(Profile)
admin.site.register(Review)
