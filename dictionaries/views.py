from django.contrib import messages
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
from rest_framework import viewsets

from .forms import CategoryForm, StatusForm, SubcategoryForm, TransactionTypeForm
from .models import Category, Status, Subcategory, TransactionType
from .serializers import (
    CategorySerializer,
    StatusSerializer,
    SubcategorySerializer,
    TransactionTypeSerializer,
)


class StatusViewSet(viewsets.ModelViewSet):
    queryset = Status.objects.all()
    serializer_class = StatusSerializer


class TransactionTypeViewSet(viewsets.ModelViewSet):
    queryset = TransactionType.objects.all()
    serializer_class = TransactionTypeSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer

    def get_queryset(self):
        qs = Category.objects.select_related('transaction_type')
        type_id = self.request.query_params.get('transaction_type')
        if type_id:
            qs = qs.filter(transaction_type_id=type_id)
        return qs


class SubcategoryViewSet(viewsets.ModelViewSet):
    serializer_class = SubcategorySerializer

    def get_queryset(self):
        qs = Subcategory.objects.select_related('category')
        category_id = self.request.query_params.get('category')
        if category_id:
            qs = qs.filter(category_id=category_id)
        return qs


DICTIONARY_CONFIG = {
    'statuses': {
        'model': Status,
        'form': StatusForm,
        'title': 'Статусы',
        'singular': 'статус',
    },
    'types': {
        'model': TransactionType,
        'form': TransactionTypeForm,
        'title': 'Типы',
        'singular': 'тип',
    },
    'categories': {
        'model': Category,
        'form': CategoryForm,
        'title': 'Категории',
        'singular': 'категорию',
    },
    'subcategories': {
        'model': Subcategory,
        'form': SubcategoryForm,
        'title': 'Подкатегории',
        'singular': 'подкатегорию',
    },
}


class DictionaryHubView(View):
    """Страница управления всеми справочниками."""

    def get(self, request):
        return render(
            request,
            'dictionaries/hub.html',
            {
                'statuses': Status.objects.all(),
                'types': TransactionType.objects.all(),
                'categories': Category.objects.select_related('transaction_type'),
                'subcategories': Subcategory.objects.select_related(
                    'category',
                    'category__transaction_type',
                ),
                'status_form': StatusForm(),
                'type_form': TransactionTypeForm(),
                'category_form': CategoryForm(),
                'subcategory_form': SubcategoryForm(),
            },
        )


class DictionaryCreateView(View):
    def post(self, request, kind):
        config = DICTIONARY_CONFIG.get(kind)
        if not config:
            messages.error(request, 'Неизвестный справочник.')
            return redirect('dictionaries:hub')

        form = config['form'](request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'{config["title"]}: запись добавлена.')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
        return redirect('dictionaries:hub')


class DictionaryUpdateView(View):
    def get(self, request, kind, pk):
        config = DICTIONARY_CONFIG.get(kind)
        if not config:
            messages.error(request, 'Неизвестный справочник.')
            return redirect('dictionaries:hub')

        obj = get_object_or_404(config['model'], pk=pk)
        form = config['form'](instance=obj)
        return render(
            request,
            'dictionaries/edit.html',
            {
                'form': form,
                'title': config['title'],
                'object': obj,
                'kind': kind,
            },
        )

    def post(self, request, kind, pk):
        config = DICTIONARY_CONFIG.get(kind)
        if not config:
            messages.error(request, 'Неизвестный справочник.')
            return redirect('dictionaries:hub')

        obj = get_object_or_404(config['model'], pk=pk)
        form = config['form'](request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, f'{config["title"]}: запись обновлена.')
            return redirect('dictionaries:hub')

        return render(
            request,
            'dictionaries/edit.html',
            {
                'form': form,
                'title': config['title'],
                'object': obj,
                'kind': kind,
            },
        )


class DictionaryDeleteView(View):
    def post(self, request, kind, pk):
        config = DICTIONARY_CONFIG.get(kind)
        if not config:
            messages.error(request, 'Неизвестный справочник.')
            return redirect('dictionaries:hub')

        obj = get_object_or_404(config['model'], pk=pk)
        try:
            obj.delete()
            messages.success(request, f'{config["title"]}: запись удалена.')
        except ProtectedError:
            messages.error(
                request,
                f'Нельзя удалить {config["singular"]}: есть связанные записи.',
            )
        return redirect('dictionaries:hub')
