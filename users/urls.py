from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-item', views.add_item, name='add_item'),
    path('view-item/', views.view_item, name='view_item'),
    path("edit-item/<int:item_id>/", views.edit_item, name="edit_item"),
    path("delete-item/<int:item_id>/", views.delete_item, name="delete_item"),
    path("expiring-soon/", views.expiring_soon, name="expiring_soon"),
    path('mark_wasted/<int:item_id>/', views.mark_wasted, name='mark_wasted'),
    path("waste-log/", views.waste_log, name="waste_log"),
    path("profile/", views.profile, name="profile"),
path("inventory_page/", views.inventory_page, name="inventory_page"),
path("profit-loss/", views.profit_loss, name="profit_loss"),
]
