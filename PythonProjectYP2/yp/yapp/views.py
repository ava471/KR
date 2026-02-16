from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Guests, Rooms, Staff, CategoryNumbers, AdditionalServices, Habitation, HabitationStatus
from .forms import GuestsForm, RoomsForm, StaffForm, CategoryNumbersForm, AdditionalServicesForm, HabitationForm
from datetime import datetime, timedelta
from django.db.models import Q
import os
import subprocess
from django.conf import settings
from openpyxl import Workbook
from io import BytesIO
from django.http import HttpResponse
from datetime import datetime


def login_view(request):
    if request.user.is_authenticated:
        return redirect('yapp:home')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if username == 'admin_hotel' and password == 'admin123':
            user, _ = User.objects.get_or_create(username='admin_hotel')
            login(request, user)
            return redirect('yapp:home')
        messages.error(request, 'Неверные учетные данные')

    return render(request, 'login.html')


@login_required
def home_view(request):
    free_rooms_count = Rooms.objects.filter(status_id=1).count()
    standard_rooms = Rooms.objects.filter(category__title='Стандарт', status_id=1).count()
    premium_rooms = Rooms.objects.filter(category__title='Полулюкс', status_id=1).count()
    luxury_rooms = Rooms.objects.filter(category__title='Люкс', status_id=1).count()
    family_rooms = Rooms.objects.filter(category__title='Семейный', status_id=1).count()
    economy_rooms = Rooms.objects.filter(category__title='Эконом', status_id=1).count()

    active_bookings_count = Habitation.objects.filter(status_id__in=[1, 2]).count()
    tomorrow_check_ins = Habitation.objects.filter(arrival_date=datetime.today().date() + timedelta(days=1)).count()
    tomorrow_check_outs = Habitation.objects.filter(departure_date=datetime.today().date() + timedelta(days=1)).count()

    today = datetime.today().date()
    today_bookings = Habitation.objects.filter(arrival_date__lte=today, departure_date__gt=today)
    today_revenue = sum((today - b.arrival_date).days * b.room.category.price_days for b in today_bookings)

    tomorrow = today + timedelta(days=1)
    tomorrow_bookings = Habitation.objects.filter(arrival_date__lte=tomorrow, departure_date__gt=tomorrow)
    tomorrow_revenue = sum((tomorrow - b.arrival_date).days * b.room.category.price_days for b in tomorrow_bookings)

    return render(request, 'home.html', {
        'page_title': 'Главная',
        'page_subtitle': 'Управление гостиницей',
        'free_rooms_count': free_rooms_count,
        'standard_rooms': standard_rooms,
        'premium_rooms': premium_rooms,
        'luxury_rooms': luxury_rooms,
        'family_rooms': family_rooms,
        'economy_rooms': economy_rooms,
        'active_bookings_count': active_bookings_count,
        'tomorrow_check_ins': tomorrow_check_ins,
        'tomorrow_check_outs': tomorrow_check_outs,
        'today_revenue': int(today_revenue),
        'tomorrow_revenue': int(tomorrow_revenue)
    })

@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def guests_view(request):
    form = GuestsForm()
    guests = Guests.objects.all()

    search_query = request.GET.get('search', '')
    if search_query:
        guests = guests.filter(
            Q(fio__icontains=search_query) |
            Q(passport_serial_number__icontains=search_query) |
            Q(telephone__icontains=search_query)
        )

        search_value = search_query
    else:
        search_value = ''

    if request.method == 'POST':
        delete_id = request.POST.get("delete_id")
        if delete_id:
            Guests.objects.filter(id=delete_id).delete()
            messages.success(request, 'Гость успешно удален!')
            return redirect('yapp:guests')

        form = GuestsForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Гость успешно добавлен!')
            return redirect('yapp:guests')

    return render(request, 'guests.html', {
        'form': form,
        'guests': guests,
        'search_value': search_value
    })


@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def edit_guest_view(request, guest_id):
    guest = get_object_or_404(Guests, id=guest_id)

    if request.method == 'POST':
        form = GuestsForm(request.POST, instance=guest)
        if form.is_valid():
            form.save()
            messages.success(request, 'Гость успешно обновлен!')
            return redirect('yapp:guests')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = GuestsForm(instance=guest)

    return render(request, 'edit_guest.html', {
        'page_title': 'Редактировать гостя',
        'page_subtitle': f'Редактирование гостя (ID: {guest_id})',
        'form': form,
        'guest_id': guest_id
    })

@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def rooms_view(request):
    form = RoomsForm()
    rooms = Rooms.objects.all()

    return render(request, 'rooms.html', {
        'form': form,
        'rooms': rooms
    })


@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def edit_room_view(request, room_id):
    room = get_object_or_404(Rooms, id=room_id)

    if request.method == 'POST':
        form = RoomsForm(request.POST, instance=room)
        if form.is_valid():
            form.save()
            messages.success(request, 'Номер успешно обновлен!')
            return redirect('yapp:rooms')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = RoomsForm(instance=room)

    return render(request, 'edit_room.html', {
        'page_title': 'Редактировать номер',
        'page_subtitle': f'Редактирование номера (ID: {room_id})',
        'form': form,
        'room_id': room_id
    })

@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def staff_view(request):
    form = StaffForm()
    staffs = Staff.objects.all()

    if request.method == 'POST':
        delete_id = request.POST.get("delete_id")
        if delete_id:
            Staff.objects.filter(id=delete_id).delete()
            messages.success(request, 'Сотрудник успешно удален!')
            return redirect('yapp:staff')

        form = StaffForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Сотрудник успешно добавлен!')
            return redirect('yapp:staff')

    return render(request, 'staff.html', {
        'form': form,
        'staffs': staffs
    })


@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def edit_staff_view(request, staff_id):
    staff = get_object_or_404(Staff, id=staff_id)

    if request.method == 'POST':
        form = StaffForm(request.POST, instance=staff)
        if form.is_valid():
            form.save()
            messages.success(request, 'Сотрудник успешно обновлен!')
            return redirect('yapp:staff')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = StaffForm(instance=staff)

    return render(request, 'edit_staff.html', {
        'page_title': 'Редактировать сотрудника',
        'page_subtitle': f'Редактирование сотрудника (ID: {staff_id})',
        'form': form,
        'staff_id': staff_id
    })

@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def category_numbers_view(request):
    form = CategoryNumbersForm()
    categories = CategoryNumbers.objects.all()

    if request.method == 'POST':
        delete_id = request.POST.get("delete_id")
        if delete_id:
            CategoryNumbers.objects.filter(id=delete_id).delete()
            messages.success(request, 'Категория успешно удалена!')
            return redirect('yapp:category_numbers')

        form = CategoryNumbersForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Категория успешно добавлена!')
            return redirect('yapp:category_numbers')

    return render(request, 'category_numbers.html', {
        'form': form,
        'categories': categories
    })


@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def edit_category_view(request, category_id):
    category = get_object_or_404(CategoryNumbers, id=category_id)

    if request.method == 'POST':
        form = CategoryNumbersForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Категория успешно обновлена!')
            return redirect('yapp:category_numbers')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = CategoryNumbersForm(instance=category)

    return render(request, 'edit_category.html', {
        'page_title': 'Редактировать категорию',
        'page_subtitle': f'Редактирование категории (ID: {category_id})',
        'form': form,
        'category_id': category_id
    })

@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def additional_services_view(request):
    form = AdditionalServicesForm()
    services = AdditionalServices.objects.all()

    if request.method == 'POST':
        delete_id = request.POST.get("delete_id")
        if delete_id:
            AdditionalServices.objects.filter(id=delete_id).delete()
            messages.success(request, 'Услуга успешно удалена!')
            return redirect('yapp:additional_services')

        form = AdditionalServicesForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Услуга успешно добавлена!')
            return redirect('yapp:additional_services')

    return render(request, 'additional_services.html', {
        'form': form,
        'services': services
    })


@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def edit_service_view(request, service_id):
    service = get_object_or_404(AdditionalServices, id=service_id)

    if request.method == 'POST':
        form = AdditionalServicesForm(request.POST, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, 'Услуга успешно обновлена!')
            return redirect('yapp:additional_services')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = AdditionalServicesForm(instance=service)

    return render(request, 'edit_service.html', {
        'page_title': 'Редактировать услугу',
        'page_subtitle': f'Редактирование услуги (ID: {service_id})',
        'form': form,
        'service_id': service_id
    })

@login_required
def habitation_view(request):
    form = HabitationForm()
    habitation_list = Habitation.objects.all()
    guests = Guests.objects.all()
    statuses = HabitationStatus.objects.all()

    filter_status = request.GET.get('filter_status', '')
    filter_check_in = request.GET.get('filter_check_in', '')
    filter_check_out = request.GET.get('filter_check_out', '')

    if filter_status:
        habitation_list = habitation_list.filter(status_id=filter_status)
    if filter_check_in:
        habitation_list = habitation_list.filter(arrival_date__gte=filter_check_in)
    if filter_check_out:
        habitation_list = habitation_list.filter(departure_date__lte=filter_check_out)

    if request.method == 'POST':
        delete_id = request.POST.get("delete_id")
        if delete_id:
            Habitation.objects.filter(id=delete_id).delete()
            messages.success(request, 'Бронирование успешно удалено!')
            return redirect('yapp:habitation')

        form = HabitationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Бронирование успешно добавлено!')
            return redirect('yapp:habitation')

    return render(request, 'habitation.html', {
        'form': form,
        'habitation_list': habitation_list,
        'guests': guests,
        'statuses': statuses,
        'filter_status': filter_status,
        'filter_check_in': filter_check_in,
        'filter_check_out': filter_check_out
    })


@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def edit_habitation_view(request, habitation_id):
    habitation = get_object_or_404(Habitation, id=habitation_id)

    if request.method == 'POST':
        form = HabitationForm(request.POST, instance=habitation)
        if form.is_valid():
            form.save()
            messages.success(request, 'Бронирование успешно обновлено!')
            return redirect('yapp:habitation')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = HabitationForm(instance=habitation)

    return render(request, 'edit_habitation.html', {
        'page_title': 'Редактировать бронирование',
        'page_subtitle': f'Редактирование бронирования (ID: {habitation_id})',
        'form': form,
        'habitation_id': habitation_id
    })

@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def admin_panel_view(request):
    total_users = User.objects.count()
    total_staff = Staff.objects.count()
    total_categories = CategoryNumbers.objects.count()
    total_guests = Guests.objects.count()
    total_rooms = Rooms.objects.count()
    total_bookings = Habitation.objects.count()

    active_bookings = Habitation.objects.filter(status_id=1).count()
    upcoming_bookings = Habitation.objects.filter(arrival_date__gt=datetime.now().date()).count()

    today = datetime.now().date()
    today_bookings = Habitation.objects.filter(arrival_date__lte=today, departure_date__gt=today)
    today_revenue = sum((today - b.arrival_date).days * b.room.category.price_days for b in today_bookings)

    users = User.objects.all().order_by('-date_joined')

    if request.method == 'POST':
        if 'delete_user' in request.POST:
            user_id = request.POST.get('user_id')
            try:
                user = User.objects.get(id=user_id)
                if user.username != 'admin_hotel':
                    user.delete()
                    messages.success(request, f'Пользователь {user.username} успешно удален')
                else:
                    messages.error(request, 'Нельзя удалить администратора')
            except User.DoesNotExist:
                messages.error(request, 'Пользователь не найден')
            return redirect('yapp:admin_panel')

    return render(request, 'admin_panel.html', {
        'page_title': 'Панель администратора',
        'page_subtitle': 'Управление системой',
        'total_users': total_users,
        'total_staff': total_staff,
        'total_categories': total_categories,
        'total_guests': total_guests,
        'total_rooms': total_rooms,
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
        'upcoming_bookings': upcoming_bookings,
        'today_revenue': int(today_revenue),
        'users': users,
        'occupancy_rate': calculate_occupancy_rate(),
        'revenue_growth': calculate_revenue_growth(),
    })


def calculate_occupancy_rate():
    total_rooms = Rooms.objects.count()
    occupied_rooms = Rooms.objects.exclude(status_id=1).count()
    return int((occupied_rooms / max(total_rooms, 1)) * 100)


def calculate_revenue_growth():
    today = datetime.now().date()
    start_of_month = datetime(today.year, today.month, 1).date()

    current_month_revenue = sum(
        (b.departure_date - b.arrival_date).days * b.room.category.price_days
        for b in Habitation.objects.filter(arrival_date__gte=start_of_month)
    )

    last_month = start_of_month - timedelta(days=1)
    start_of_last_month = datetime(last_month.year, last_month.month, 1).date()

    last_month_revenue = sum(
        (b.departure_date - b.arrival_date).days * b.room.category.price_days
        for b in Habitation.objects.filter(arrival_date__gte=start_of_last_month)
    )

    if last_month_revenue == 0:
        return 100

    growth = ((current_month_revenue - last_month_revenue) / last_month_revenue) * 100
    return int(min(max(growth, -100), 200))


def logout_view(request):
    logout(request)
    return redirect('yapp:login')


@login_required
@user_passes_test(lambda u: u.username == 'admin_hotel')
def generate_report_view(request):
    if request.method == 'POST':
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')

        try:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
        except:
            messages.error(request, 'Некорректный формат даты')
            return render(request, 'generate_report_form.html')

        bookings = Habitation.objects.filter(
            arrival_date__gte=start,
            arrival_date__lte=end
        ).select_related('client', 'room', 'status', 'employee')

        wb = Workbook()
        ws = wb.active
        ws.title = "Отчет бронирования"

        headers = ["Дата бронирования", "Гость", "Дата заезда", "Дата выезда", "Сумма"]
        ws.append(headers)

        for booking in bookings:
            try:
                payment = booking.paymentperformance_set.first()
                total_cost = payment.total_cost if payment else 0
            except Exception as e:
                total_cost = 0
                print(f"Ошибка при получении оплаты: {e}")

            row = [
                booking.arrival_date.strftime('%d.%m.%Y'),
                booking.client.fio,
                booking.arrival_date.strftime('%d.%m.%Y'),
                booking.departure_date.strftime('%d.%m.%Y'),
                total_cost
            ]
            ws.append(row)

        buffer = BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        response = HttpResponse(buffer,
                                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="report_{start_date}_to_{end_date}.xlsx"'
        return response
    else:
        return render(request, 'generate_report_form.html')