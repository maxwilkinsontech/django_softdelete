from django.db import models

from django_softdelete.models import SoftDeleteModel


class Employee(SoftDeleteModel):
    name = models.CharField(max_length=32)


class DeletedEmployeeProxy(Employee):
    class Meta:
        proxy = True


class GlobalEmployeeProxy(Employee):
    class Meta:
        proxy = True


class Shop(SoftDeleteModel):
    name = models.CharField(max_length=32)
    is_active = models.BooleanField(default=True)
    employees = models.ManyToManyField(
        Employee,
        through='ShopEmployee',
    )


class ShopEmployee(SoftDeleteModel):
    shop = models.ForeignKey(
        Shop, on_delete=models.CASCADE, related_name='sellers',
    )
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name='shops',
    )


class Category(SoftDeleteModel):
    name = models.CharField(max_length=32)


class ProductImage(SoftDeleteModel):
    name = models.CharField(max_length=32)


class ProductLanding(SoftDeleteModel):
    text = models.TextField()


class ProductAbstract(SoftDeleteModel):
    product_number = models.CharField(max_length=8)
    name = models.CharField(max_length=32)
    price = models.PositiveSmallIntegerField()
    is_active = models.BooleanField(default=True)

    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)

    images = models.ManyToManyField(ProductImage)

    landing = models.OneToOneField(ProductLanding, on_delete=models.CASCADE, null=True)

    class Meta:
        abstract = True


class Product(ProductAbstract):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)


class ProductRestrictedCategory(ProductAbstract):
    category = models.ForeignKey(Category, on_delete=models.RESTRICT)


class Option(SoftDeleteModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    name = models.CharField(max_length=32)


class Color(SoftDeleteModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    name = models.CharField(max_length=32)


class Order(SoftDeleteModel):
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    name = models.CharField(max_length=32)


class Lead(SoftDeleteModel):
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=32)


class ProductNotSoftRelations(ProductAbstract):
    pass  # related to NotSoftRelatedModel with a revers relation


class NotSoftRelatedModel(models.Model):
    product = models.ForeignKey(
        ProductNotSoftRelations, on_delete=models.CASCADE, null=True
    )


class NotSoftOneToOneModel(models.Model):
    product = models.OneToOneField(
        ProductNotSoftRelations, on_delete=models.CASCADE, null=True
    )


class Report(SoftDeleteModel):
    name = models.CharField(max_length=32)


class ReportSnapshot(SoftDeleteModel):
    # The related_name of this one-to-one ("snapshot") collides with the name of
    # another field on this model. This shape used to defeat the marker-based
    # one-to-one recursion guard: both directions of the cascade resolved to the
    # same guard branch and delete()/restore() recursed forever.
    report = models.OneToOneField(
        Report, on_delete=models.CASCADE, related_name='snapshot',
    )
    snapshot = models.CharField(max_length=32, blank=True)


class Ledger(SoftDeleteModel):
    name = models.CharField(max_length=32)


class LedgerEntry(SoftDeleteModel):
    # Self-referential PROTECT chain: an entry cannot be deleted directly while a
    # successor points at it, but deleting the whole ledger must delete the chain.
    ledger = models.ForeignKey(
        Ledger, on_delete=models.CASCADE, related_name='entries',
    )
    previous = models.OneToOneField(
        'self', on_delete=models.PROTECT, null=True, blank=True, related_name='next',
    )
