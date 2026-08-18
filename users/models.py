from datetime import timezone

from django.db import models

class User(models.Model):
    username = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)  # hashed later

    def __str__(self):
        return self.username
from django.db import models

# Create your models here.
class GroceryItem(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    quantity = models.PositiveIntegerField()
    purchase = models.DateField()
    expiry = models.DateField()
    mrp = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  # NEW
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    supplier = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.name



class WastedItem(models.Model):
    item_name = models.CharField(max_length=100)
    category = models.CharField(max_length=50)
    quantity_wasted = models.FloatField()
    waste_date = models.DateField(auto_now_add=True)
    reason = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.item_name} - {self.quantity_wasted}"

class WastedGroceryItem(models.Model):
    name = models.CharField(max_length=200)
    quantity = models.IntegerField(default=1)
    reason = models.CharField(
        max_length=255,
        choices=[
            ('expired', 'Expired'),
            ('damaged', 'Damaged'),
            ('manual', 'Manually Discarded')
        ]
    )
    waste_date = models.DateTimeField(default=timezone)

    def _str_(self):
        return f"{self.name} - {self.reason}"






