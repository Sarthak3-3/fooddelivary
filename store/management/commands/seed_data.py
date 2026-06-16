from decimal import Decimal
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from store.models import Category, Coupon, FoodItem, Order, OrderItem, Profile, Restaurant, Review


class Command(BaseCommand):
    help = "Add sample NepaliKhana restaurants, foods, coupons, customer, and order."

    def handle(self, *args, **options):
        restaurants_data = [
            ("Himalayan Momo House", "Putalisadak, Kathmandu", "9801001001", "4.8"),
            ("Thakali Bhanchha Ghar", "New Baneshwor, Kathmandu", "9801001002", "4.7"),
            ("Newa Sekuwa Corner", "Jawalakhel, Lalitpur", "9801001003", "4.6"),
            ("Pokhara Chowmein Station", "Lakeside Road, Pokhara", "9801001004", "4.5"),
        ]
        restaurants = {}
        for name, address, phone, rating in restaurants_data:
            restaurants[name], _ = Restaurant.objects.update_or_create(
                name=name,
                defaults={"address": address, "phone": phone, "rating": Decimal(rating), "is_open": True},
            )

        categories_data = [
            ("Momo", "Steamed and fried dumplings with achar."),
            ("Thakali Set", "Traditional Nepali khana set with dal, bhat, tarkari, and achar."),
            ("Sekuwa", "Smoky grilled meat and spicy local sides."),
            ("Noodles", "Chowmein and Nepali-style noodles."),
            ("Snacks", "Chatpate, samosa, and quick bites."),
        ]
        categories = {}
        for name, description in categories_data:
            categories[name], _ = Category.objects.update_or_create(name=name, defaults={"description": description})

        foods_data = [
            ("Buff Momo", "Momo", "Himalayan Momo House", "Juicy buff momo served with spicy tomato achar.", "180.00", "4.8"),
            ("Chicken Jhol Momo", "Momo", "Himalayan Momo House", "Chicken momo dipped in hot Nepali jhol achar.", "220.00", "4.9"),
            ("Veg Momo", "Momo", "Himalayan Momo House", "Fresh vegetable momo with sesame achar.", "150.00", "4.5"),
            ("Chicken Thakali Set", "Thakali Set", "Thakali Bhanchha Ghar", "Rice, dal, chicken curry, greens, gundruk, and achar.", "420.00", "4.7"),
            ("Veg Thakali Set", "Thakali Set", "Thakali Bhanchha Ghar", "Classic vegetarian thakali meal with seasonal vegetables.", "320.00", "4.6"),
            ("Pork Sekuwa", "Sekuwa", "Newa Sekuwa Corner", "Chargrilled pork sekuwa with beaten rice and achar.", "380.00", "4.6"),
            ("Chicken Sekuwa", "Sekuwa", "Newa Sekuwa Corner", "Smoky chicken sekuwa marinated with Nepali spices.", "350.00", "4.5"),
            ("Chicken Chowmein", "Noodles", "Pokhara Chowmein Station", "Wok-fried noodles with chicken, vegetables, and house sauce.", "260.00", "4.4"),
            ("Veg Chowmein", "Noodles", "Pokhara Chowmein Station", "Fresh vegetable chowmein with Nepali masala flavor.", "200.00", "4.3"),
            ("Chatpate", "Snacks", "Newa Sekuwa Corner", "Tangy, spicy street-style chatpate.", "120.00", "4.4"),
        ]
        food_objects = {}
        for name, category, restaurant, description, price, rating in foods_data:
            food_objects[name], _ = FoodItem.objects.update_or_create(
                name=name,
                defaults={
                    "category": categories[category],
                    "restaurant": restaurants[restaurant],
                    "description": description,
                    "price": Decimal(price),
                    "rating": Decimal(rating),
                    "is_available": True,
                },
            )

        coupon, _ = Coupon.objects.update_or_create(
            code="NEPALI10",
            defaults={"discount_percent": 10, "active": True},
        )

        customer, created = User.objects.get_or_create(username="demo_customer", defaults={"email": "demo@nepalikhana.com"})
        if created:
            customer.set_password("Demo@12345")
            customer.save()
        Profile.objects.update_or_create(
            user=customer,
            defaults={"phone": "9800000000", "address": "Maitidevi, Kathmandu"},
        )

        if not Order.objects.filter(user=customer).exists():
            order = Order.objects.create(
                user=customer,
                full_name="Demo Customer",
                phone="9800000000",
                address="Maitidevi, Kathmandu",
                payment_method="Cash on Delivery",
                coupon=coupon,
                discount_amount=Decimal("40.00"),
                total_amount=Decimal("360.00"),
                status="Preparing",
            )
            OrderItem.objects.create(order=order, food=food_objects["Buff Momo"], food_name="Buff Momo", price=Decimal("180.00"), quantity=1)
            OrderItem.objects.create(order=order, food=food_objects["Veg Chowmein"], food_name="Veg Chowmein", price=Decimal("200.00"), quantity=1)

        Review.objects.get_or_create(
            user=customer,
            food=food_objects["Chicken Jhol Momo"],
            defaults={"rating": 5, "comment": "Hot, spicy, and delivered fast."},
        )

        self.stdout.write(self.style.SUCCESS("NepaliKhana sample data added successfully."))
