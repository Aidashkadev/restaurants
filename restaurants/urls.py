from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LogoutView

from .api import search_dishes
from .views import (
    SearchPage,
    auth_gate,
    DishListView,
    DishCreateView,
    DishUpdateView,
    DishDeleteView,
    ReviewCreateView,
    DishDetailView,
    export_dish_pdf,
    DishPDFView,
)

app_name = 'restaurants'

urlpatterns = [
    path('', SearchPage.as_view(), name='search_page'),

    path('api/search/', search_dishes, name='search_api'),

    path('auth/gate/', auth_gate, name='auth_gate'),

    path('dishes/', DishListView.as_view(), name='dish-list'),
    path('dishes/add/', DishCreateView.as_view(), name='dish-add'),
    path('dishes/<int:pk>/', DishDetailView.as_view(), name='dish-detail'),
    path('dishes/<int:pk>/edit/', DishUpdateView.as_view(), name='dish-edit'),
    path('dishes/<int:pk>/delete/', DishDeleteView.as_view(), name='dish-delete'),
    path('dishes/<int:dish_id>/review/', ReviewCreateView.as_view(), name='add-review'),

    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),

    path('dishes/<int:pk>/pdf/', export_dish_pdf, name='dish-pdf'),
    # path('dishes/pdf/', DishPDFView.as_view(), name='dishes_pdf'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)