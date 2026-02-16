# yapp/urls.py

from django.urls import path
from . import views

app_name = 'yapp'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('home/', views.home_view, name='home'),
    path('guests/', views.guests_view, name='guests'),
    path('guests/edit/<int:guest_id>/', views.edit_guest_view, name='edit_guest'),
    path('rooms/', views.rooms_view, name='rooms'),
    path('rooms/edit/<int:room_id>/', views.edit_room_view, name='edit_room'),
    path('staff/', views.staff_view, name='staff'),
    path('staff/edit/<int:staff_id>/', views.edit_staff_view, name='edit_staff'),
    path('category-numbers/', views.category_numbers_view, name='category_numbers'),
    path('category-numbers/edit/<int:category_id>/', views.edit_category_view, name='edit_category'),
    path('additional-services/', views.additional_services_view, name='additional_services'),
    path('additional-services/edit/<int:service_id>/', views.edit_service_view, name='edit_service'),
    path('habitation/', views.habitation_view, name='habitation'),
    path('habitation/edit/<int:habitation_id>/', views.edit_habitation_view, name='edit_habitation'),
    path('admin-panel/', views.admin_panel_view, name='admin_panel'),
    path('generate-report/', views.generate_report_view, name='generate_report'),
]
