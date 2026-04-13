from django.db import models

# Create your models here.
class Usersign(models.Model):
    Name=models.CharField(max_length=40)
    Email=models.EmailField()
    Contact=models.BigIntegerField()
    Password=models.CharField(max_length=20)
    CPassword=models.CharField(max_length=20)


class Bikemodel(models.Model):
    modelname = models.CharField(max_length=50)
    engine = models.IntegerField()
    color = models.CharField(max_length=30)
    
class Bikeitems(models.Model):
    bikemodel = models.ForeignKey(Bikemodel, on_delete=models.CASCADE)
    itemname = models.CharField(max_length=50)
    price = models.FloatField()
    description = models.TextField()
    itemimage = models.ImageField(upload_to='bike_images/')
    rating = models.FloatField()

class Cart(models.Model):
    user = models.ForeignKey(Usersign, on_delete=models.CASCADE)
    item = models.ForeignKey(Bikeitems, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    

class Order(models.Model):
    order_id = models.CharField(max_length=100)
    amount = models.IntegerField()
    rezorpay = models.CharField(max_length=100, blank=True)
    patment_status =models.BooleanField(default=False)