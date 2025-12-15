import os
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView, DetailView, View
from django.urls import reverse_lazy, reverse
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, render, redirect
from django.http import HttpResponse
from django.contrib import messages
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from .models import Dish, Review
from .forms import DishForm, ReviewForm


class SearchPage(TemplateView):
    template_name = "restaurants/search.html"


class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        messages.error(self.request, 'Только администраторы могут выполнять это действие.')
        return redirect(reverse('restaurants:search_page'))


class DishListView(LoginRequiredMixin, ListView):
    model = Dish
    template_name = 'restaurants/dishes_list.html'


class DishCreateView(LoginRequiredMixin, StaffRequiredMixin, CreateView):
    model = Dish
    form_class = DishForm
    template_name = 'restaurants/dishes_form.html'
    success_url = reverse_lazy('restaurants:dish-list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class DishUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = Dish
    form_class = DishForm
    template_name = 'restaurants/dishes_form.html'
    success_url = reverse_lazy('restaurants:dish-list')


class DishDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = Dish
    template_name = 'restaurants/dishes_confirm_delete.html'
    success_url = reverse_lazy('restaurants:dish-list')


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
        form.instance.author = self.request.user
        form.instance.dish_id = self.kwargs['dish_id']
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('restaurants:dish-detail', kwargs={'pk': self.kwargs['dish_id']})


@login_required
def export_dish_pdf(request, pk):
    dish = get_object_or_404(Dish, pk=pk)
    reviews = dish.reviews.select_related('author').all()

    font_path = os.path.join('restaurants', 'templates', 'restaurants', 'fonts', 'DejaVuSans.ttf')
    pdfmetrics.registerFont(TTFont('DejaVuSans', font_path))

    filename = f"{dish.name.replace('/', '_')}_{dish.pk}.pdf"
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    doc = SimpleDocTemplate(response, pagesize=A4,
                            rightMargin=20*mm, leftMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()

    for style_name in styles.byName:
        styles.byName[style_name].fontName = 'DejaVuSans'

    story = []

    story.append(Paragraph(dish.name, styles["Title"]))
    story.append(Spacer(1, 6))

    story.append(Paragraph(f"<b>Ресторан:</b> {dish.restaurant.name}", styles["Normal"]))
    if dish.price is not None:
        story.append(Paragraph(f"<b>Цена:</b> {dish.price} ₽", styles["Normal"]))
    story.append(Spacer(1, 6))

    if dish.description:
        story.append(Paragraph("<b>Описание:</b>", styles["Heading3"]))
        story.append(Paragraph(dish.description.replace('\n', '<br/>'), styles["BodyText"]))
        story.append(Spacer(1, 8))

    if hasattr(dish, "ingredients") and dish.ingredients.exists():
        ingredients = ", ".join([ing.name for ing in dish.ingredients.all()])
        story.append(Paragraph(f"<b>Ингредиенты:</b> {ingredients}", styles["BodyText"]))
        story.append(Spacer(1, 8))

    img_path = None
    if dish.photo:
        try:
            img_path = dish.photo.path
        except ValueError:
            img_path = None

    if img_path and os.path.exists(img_path):
        story.append(Image(img_path, width=120*mm, height=120*mm))
        story.append(Spacer(1, 6))
    else:
        story.append(Paragraph("Фото отсутствует", styles["BodyText"]))
        story.append(Spacer(1, 6))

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
            p.drawString(50, y, f"{dish.name} — {dish.price} ₽")
            y -= 20

        p.showPage()
        p.save()
        return response


def auth_gate(request):
    if request.user.is_authenticated:
        return redirect('restaurants:search_page')

    if request.method == 'POST':
        if 'login' in request.POST:
            username = request.POST['username'].strip()
            password = request.POST['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {username}!')
                return redirect('restaurants:search_page')
            else:
                messages.error(request, 'Неверный логин или пароль.')

        elif 'register' in request.POST:
            form = UserCreationForm(request.POST)
            if form.is_valid():
                form.save()
                username = form.cleaned_data.get('username')
                messages.success(request, f'Аккаунт {username} успешно создан! Теперь войдите.')
                return redirect('restaurants:search_page')
            else:
                for err in form.errors.values():
                    messages.error(request, err[0])

    return redirect('restaurants:search_page')


@login_required
def search_view(request):
    query = request.GET.get('q', '')
    dishes = Dish.objects.all()
    if query:
        query_norm = query.replace(" ", "").replace("-", "").lower()
        dishes = [dish for dish in dishes if query_norm in dish.name.replace(" ", "").replace("-", "").lower()]
    return render(request, 'search.html', {'dishes': dishes, 'query': query})