from turtle import home
from django.urls import path
from .api import search_dishes
from .views import SearchPage, export_dish_pdf, some_home_view, user_login
from .views import DishListView, DishCreateView, DishUpdateView, DishDeleteView, ReviewCreateView, DishDetailView
app_name = 'restaurants'   # ← добавляем namespace, очень полезно
from django.contrib.auth.views import LogoutView
from restaurants.views import DishPDFView
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('', SearchPage.as_view(), name='search_page'),
    path('search/', search_dishes, name='search_api'),
    path('dishes/', DishListView.as_view(), name='dish-list'),
    path('dishes/add/', DishCreateView.as_view(), name='dish-add'),
    path('dishes/<int:pk>/edit/', DishUpdateView.as_view(), name='dish-edit'),
    path('dishes/<int:pk>/delete/', DishDeleteView.as_view(), name='dish-delete'),
    path('dishes/<int:dish_id>/review/', ReviewCreateView.as_view(), name='add-review'),
    # restaurants/urls.py — добавь эту строку
    path('dishes/<int:pk>/', DishDetailView.as_view(), name='dish-detail'),
    path("logout/", LogoutView.as_view(), name="logout"),
    path('dishes/<int:pk>/pdf/', export_dish_pdf, name='dish-pdf'),
    path('dishes/pdf/', DishPDFView.as_view(), name='dishes_pdf'),
    path('login/', user_login, name='login'),
    path('', some_home_view, name='home'),  # главная страница после входа
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

