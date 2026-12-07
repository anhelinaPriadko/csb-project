from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('reset-pin/', views.reset_password_with_pin, name='reset_pin'),
    path('note/<int:note_id>/', views.note_detail, name='note_detail'),
    path('search/', views.search_notes, name='search_notes'),
]