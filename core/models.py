from django.db import models
from django.utils import timezone
from datetime import timedelta


class Client(models.Model):
    class ClientType(models.TextChoices):
        INDIVIDUAL = "individual", "Физ"
        COMPANY = "company", "Юр"

    client_type = models.CharField(max_length=20, choices=ClientType.choices, default=ClientType.INDIVIDUAL)
    name = models.CharField("ФИО / Название компании", max_length=255)
    inn = models.CharField("ИНН (юр)", max_length=32, blank=True, null=True)
    phone = models.CharField("Телефон", max_length=32, blank=True, null=True)
    discount_percent = models.PositiveSmallIntegerField("% скидки", default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.get_client_type_display()})"


class PriceCategory(models.Model):
    name = models.CharField(max_length=150, unique=True)

    def __str__(self):
        return self.name


class PriceSubCategory(models.Model):
    category = models.ForeignKey(PriceCategory, on_delete=models.CASCADE, related_name="subcategories")
    name = models.CharField(max_length=150)

    class Meta:
        unique_together = ("category", "name")

    def __str__(self):
        return f"{self.category} / {self.name}"


class PriceItem(models.Model):
    category = models.ForeignKey(PriceCategory, on_delete=models.PROTECT, related_name="items")
    subcategory = models.ForeignKey(PriceSubCategory, on_delete=models.PROTECT, related_name="items")
    name = models.CharField("Название услуги", max_length=200)
    price = models.DecimalField(max_digits=12, decimal_places=2)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} — {self.price}"


class Order(models.Model):
    class WorkStatus(models.TextChoices):
        CREATED = "created", "Создано"
        IN_WORK = "in_work", "Принято в работу"
        DONE = "done", "Выполнено / Сдано"
        PROBLEM = "problem", "Проблема"

    client = models.ForeignKey(Client, on_delete=models.PROTECT, related_name="orders")

    received_at = models.DateField("Дата приема", default=timezone.localdate)
    days_to_complete = models.PositiveSmallIntegerField("Срок исполнения (дней)", default=2)
    due_date = models.DateField("Дата исполнения", blank=True, null=True)

    extra_discount_percent = models.PositiveSmallIntegerField("Доп скидка %", default=0)
    note = models.TextField("Заметки", blank=True, null=True)

    work_status = models.CharField(max_length=20, choices=WorkStatus.choices, default=WorkStatus.CREATED)

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # пересчет due_date
        if self.received_at and self.days_to_complete is not None:
            self.due_date = self.received_at + timedelta(days=int(self.days_to_complete))
        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        if not self.due_date:
            return False
        if self.work_status == self.WorkStatus.DONE:
            return False
        return timezone.localdate() > self.due_date

    def __str__(self):
        return f"Заказ #{self.pk} — {self.client}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    price_item = models.ForeignKey(PriceItem, on_delete=models.PROTECT)
    qty = models.PositiveSmallIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

    def save(self, *args, **kwargs):
        if not self.unit_price:
            self.unit_price = self.price_item.price
        self.line_total = self.unit_price * self.qty
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.price_item.name} x{self.qty}"