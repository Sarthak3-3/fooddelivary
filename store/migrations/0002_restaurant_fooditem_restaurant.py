from decimal import Decimal
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("store", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Restaurant",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=150)),
                ("address", models.CharField(max_length=255)),
                ("phone", models.CharField(blank=True, max_length=20)),
                ("rating", models.DecimalField(decimal_places=1, default=Decimal("4.5"), max_digits=3)),
                ("is_open", models.BooleanField(default=True)),
            ],
        ),
        migrations.AddField(
            model_name="fooditem",
            name="restaurant",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="foods", to="store.restaurant"),
        ),
    ]
