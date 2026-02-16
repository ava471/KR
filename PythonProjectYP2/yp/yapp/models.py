from django.db import models

class AdditionalServices(models.Model):
    title = models.CharField(max_length=100)
    cost = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.title
    class Meta:
        managed = False
        db_table = 'additional_services'

class CategoryNumbers(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    price_days = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.title
    class Meta:
        managed = False
        db_table = 'category_numbers'

class Guests(models.Model):
    fio = models.CharField(db_column='FIO', max_length=100)
    birthdate = models.DateField()
    residential_address = models.CharField(max_length=200)
    passport_serial_number = models.CharField(max_length=20)
    telephone = models.CharField(max_length=20)
    email = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.fio
    class Meta:
        managed = False
        db_table = 'guests'


class Habitation(models.Model):
    client = models.ForeignKey(Guests, models.DO_NOTHING)
    room = models.ForeignKey('Rooms', models.DO_NOTHING)
    arrival_date = models.DateField()
    departure_date = models.DateField()
    status = models.ForeignKey('HabitationStatus', models.DO_NOTHING)
    employee = models.ForeignKey('Staff', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'habitation'

class HabitationStatus(models.Model):
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title
    class Meta:
        managed = False
        db_table = 'habitation_status'

class PaymentPerformance(models.Model):
    habitation = models.ForeignKey(Habitation, models.DO_NOTHING)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    class Meta:
        managed = False
        db_table = 'payment_performance'

class PaymentServices(models.Model):
    habitation = models.ForeignKey(Habitation, models.DO_NOTHING)
    service = models.ForeignKey(AdditionalServices, models.DO_NOTHING)
    quantity = models.IntegerField()
    total_cost = models.DecimalField(max_digits=10, decimal_places=2)
    class Meta:
        managed = False
        db_table = 'payment_services'

class Positions(models.Model):
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title
    class Meta:
        managed = False
        db_table = 'positions'

class Rooms(models.Model):
    floor = models.IntegerField()
    number = models.IntegerField()
    category = models.ForeignKey(CategoryNumbers, models.DO_NOTHING)
    status = models.ForeignKey('RoomsStatus', models.DO_NOTHING)

    def __str__(self):
        return f"{self.number} ({self.category.title})"
    class Meta:
        managed = False
        db_table = 'rooms'

class RoomsStatus(models.Model):
    title = models.CharField(max_length=100)

    def __str__(self):
        return self.title
    class Meta:
        managed = False
        db_table = 'rooms_status'

class Staff(models.Model):
    fio = models.CharField(db_column='FIO', max_length=100)
    address = models.CharField(max_length=100)
    telephone = models.CharField(max_length=20)
    positions = models.ForeignKey(Positions, models.DO_NOTHING)

    def __str__(self):
        return self.fio
    class Meta:
        managed = False
        db_table = 'staff'
