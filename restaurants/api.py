from django.http import JsonResponse
from .models import Dish
from django.db.models import Q

def search_dishes(request):
    query = request.GET.get('q', '').strip()
    
    if not query:
        return JsonResponse([], safe=False)
    
    dishes = Dish.objects.filter(
        Q(name__icontains=query) | Q(restaurant__name__icontains=query)
    ).select_related('restaurant')
    
    result = []
    for dish in dishes:
        result.append({
            'id': dish.id,
            'name': dish.name,
            'price': dish.price,
            'restaurant': dish.restaurant.name,
            'photo': dish.photo.url if dish.photo else '',  # <-- вот здесь полный путь
        })
    
    return JsonResponse(result, safe=False)
