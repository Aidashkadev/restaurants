from django.contrib import admin
from .models import Category, Dish, Restaurant,Ingredient, Review

@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'is_open')
    search_fields = ('name', 'owner__username')

@admin.register(Dish)
class DishAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'price', 'created_at')
    list_filter = ('restaurant',)  # <- исправлено
    search_fields = ('name', 'description')



admin.site.register(Category)
admin.site.register(Ingredient)