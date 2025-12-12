
import os
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from .models import Dish, Review
from .forms import DishForm, ReviewForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from .models import Dish



from .models import Dish 
from django.views import View

from reportlab.pdfgen import canvas


class SearchPage(TemplateView):
    template_name = "restaurants/search.html"


from .models import Dish


# views.py
from django.shortcuts import render, redirect
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login, logout

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')  # куда редиректить после входа
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


# views.py
from django.contrib.auth.decorators import login_required

@login_required(login_url='login')
def some_home_view(request):
    return render(request, 'home.html')






class OwnerRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.groups.filter(name='Owner').exists()


class DishListView(LoginRequiredMixin, ListView):
    model = Dish
    template_name = 'restaurants/dishes_list.html'


class DishCreateView(LoginRequiredMixin, CreateView):
    model = Dish
    form_class = DishForm
    template_name = 'restaurants/dishes_form.html'
    success_url = reverse_lazy('restaurants:dish-list')    # ← дефис!

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)
    
    def test_func(self):
        return self.request.user.is_staff


class DishUpdateView(LoginRequiredMixin, UpdateView):
    model = Dish
    form_class = DishForm
    template_name = 'restaurants/dishes_form.html'
    success_url = reverse_lazy('restaurants:dish-list')    # ← дефис!

    def test_func(self):
        return self.request.user.is_staff
    
class DishDeleteView(LoginRequiredMixin, DeleteView):
    model = Dish
    template_name = 'restaurants/dishes_confirm_delete.html'
    success_url = reverse_lazy('restaurants:dish-list')    # ← дефис!

    def test_func(self):
        return self.request.user.is_staff
    
# ← ВНИМАНИЕ: ЭТОТ КЛАСС ДОЛЖЕН БЫТЬ НА ТОМ ЖЕ УРОВНЕ, НЕ ВНУТРИ ДРУГОГО!
class DishDetailView(LoginRequiredMixin, DetailView):
    model = Dish
    template_name = 'restaurants/dish_detail.html'
    context_object_name = 'dish'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reviews'] = self.object.reviews.all()
        context['review_form'] = ReviewForm()
        return context


class ReviewCreateView(LoginRequiredMixin, CreateView):
    model = Review
    form_class = ReviewForm
    template_name = 'restaurants/reviews_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user  # обязательно author, не user
        form.instance.dish_id = self.kwargs['dish_id']
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('restaurants:dish-detail', kwargs={'pk': self.kwargs['dish_id']})

 
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image
@login_required
def export_dish_pdf(request, pk):
    dish = get_object_or_404(Dish, pk=pk)
    reviews = dish.reviews.select_related('author').all()

    # Регистрируем шрифт (путь относительно BASE_DIR)
    font_path = os.path.join('restaurants', 'templates', 'restaurants', 'fonts', 'DejaVuSans.ttf')
    pdfmetrics.registerFont(TTFont('DejaVuSans', font_path))

    # Создаём HTTP-ответ с PDF
    filename = f"{dish.name.replace('/', '_')}_{dish.pk}.pdf"
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    # Настройка документа
    doc = SimpleDocTemplate(response, pagesize=A4,
                            rightMargin=20*mm, leftMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()

    # Используем наш шрифт в стилях
    for style_name in styles.byName:
        styles.byName[style_name].fontName = 'DejaVuSans'

    story = []

    # Заголовок
    story.append(Paragraph(dish.name, styles["Title"]))
    story.append(Spacer(1, 6))

    # Основная информация
    story.append(Paragraph(f"<b>Ресторан:</b> {dish.restaurant.name}", styles["Normal"]))
    if dish.price is not None:
        story.append(Paragraph(f"<b>Цена:</b> {dish.price} ₽", styles["Normal"]))
    story.append(Spacer(1, 6))

    # Описание
    if dish.description:
        story.append(Paragraph("<b>Описание:</b>", styles["Heading3"]))
        story.append(Paragraph(dish.description.replace('\n', '<br/>'), styles["BodyText"]))
        story.append(Spacer(1, 8))

    # Ингредиенты
    if hasattr(dish, "ingredients") and dish.ingredients.exists():
        ingredients = ", ".join([ing.name for ing in dish.ingredients.all()])
        story.append(Paragraph(f"<b>Ингредиенты:</b> {ingredients}", styles["BodyText"]))
        story.append(Spacer(1, 8))
    # Фото блюда (если есть)
   # Фото блюда (если есть)
    img_path = None  # ← обязательно, чтобы переменная существовала

    if dish.photo:
        try:
            img_path = dish.photo.path
        except ValueError:
            img_path = None

    if img_path and os.path.exists(img_path):
        story.append(Image(img_path, width=120, height=120))
        story.append(Spacer(1, 6))
    else:
        story.append(Paragraph("Фото отсутствует", styles["BodyText"]))
        story.append(Spacer(1, 6))


    # Отзывы
    story.append(Paragraph("<b>Отзывы:</b>", styles["Heading2"]))
    story.append(Spacer(1, 4))

    if reviews.exists():
        for r in reviews:
            author = r.author.username if r.author else "Аноним"
            story.append(Paragraph(f"<b>{author}</b> — {r.rating}/5", styles["BodyText"]))
            if r.text:
                story.append(Paragraph(r.text.replace('\n', '<br/>'), styles["BodyText"]))
            story.append(Spacer(1, 6))
    else:
        story.append(Paragraph("Нет отзывов.", styles["BodyText"]))

    doc.build(story)
    return response


class DishPDFView(View):
    def get(self, request):
        dishes = Dish.objects.all()

        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="dishes.pdf"'

        p = canvas.Canvas(response)
        y = 800

        for dish in dishes:
            p.drawString(50, y, f"{dish.name} — {dish.price} сом")
            y -= 20

        p.showPage()
        p.save()
        return response