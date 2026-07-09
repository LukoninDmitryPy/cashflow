from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView
from rest_framework import viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from dictionaries.models import Category, Subcategory

from .forms import CashFlowFilterForm, CashFlowRecordForm
from .models import CashFlowRecord
from .serializers import (
    CashFlowRecordSerializer,
    CategoryOptionsSerializer,
    SubcategoryOptionsSerializer,
)


class CashFlowRecordViewSet(viewsets.ModelViewSet):
    serializer_class = CashFlowRecordSerializer

    def get_queryset(self):
        qs = CashFlowRecord.objects.select_related(
            'status',
            'transaction_type',
            'category',
            'subcategory',
        )
        params = self.request.query_params

        date_from = params.get('date_from')
        date_to = params.get('date_to')
        if date_from:
            qs = qs.filter(created_at__gte=date_from)
        if date_to:
            qs = qs.filter(created_at__lte=date_to)
        if params.get('status'):
            qs = qs.filter(status_id=params['status'])
        if params.get('transaction_type'):
            qs = qs.filter(transaction_type_id=params['transaction_type'])
        if params.get('category'):
            qs = qs.filter(category_id=params['category'])
        if params.get('subcategory'):
            qs = qs.filter(subcategory_id=params['subcategory'])
        return qs


@api_view(['GET'])
def category_options(request):
    """Категории, отфильтрованные по типу (для зависимых select)."""
    type_id = request.query_params.get('transaction_type')
    qs = Category.objects.all()
    if type_id:
        qs = qs.filter(transaction_type_id=type_id)
    return Response(CategoryOptionsSerializer(qs, many=True).data)


@api_view(['GET'])
def subcategory_options(request):
    """Подкатегории, отфильтрованные по категории."""
    category_id = request.query_params.get('category')
    qs = Subcategory.objects.all()
    if category_id:
        qs = qs.filter(category_id=category_id)
    return Response(SubcategoryOptionsSerializer(qs, many=True).data)


class RecordListView(ListView):
    model = CashFlowRecord
    template_name = 'cashflow/record_list.html'
    context_object_name = 'records'
    paginate_by = 20

    def get_queryset(self):
        qs = CashFlowRecord.objects.select_related(
            'status',
            'transaction_type',
            'category',
            'subcategory',
        )
        self.filter_form = CashFlowFilterForm(self.request.GET or None)
        if self.filter_form.is_valid():
            data = self.filter_form.cleaned_data
            if data.get('date_from'):
                qs = qs.filter(created_at__gte=data['date_from'])
            if data.get('date_to'):
                qs = qs.filter(created_at__lte=data['date_to'])
            if data.get('status'):
                qs = qs.filter(status=data['status'])
            if data.get('transaction_type'):
                qs = qs.filter(transaction_type=data['transaction_type'])
            if data.get('category'):
                qs = qs.filter(category=data['category'])
            if data.get('subcategory'):
                qs = qs.filter(subcategory=data['subcategory'])
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = self.filter_form
        return context


class RecordCreateView(CreateView):
    model = CashFlowRecord
    form_class = CashFlowRecordForm
    template_name = 'cashflow/record_form.html'
    success_url = reverse_lazy('cashflow:list')

    def form_valid(self, form):
        messages.success(self.request, 'Запись успешно создана.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Новая запись ДДС'
        context['submit_label'] = 'Создать'
        return context


class RecordUpdateView(UpdateView):
    model = CashFlowRecord
    form_class = CashFlowRecordForm
    template_name = 'cashflow/record_form.html'
    success_url = reverse_lazy('cashflow:list')

    def form_valid(self, form):
        messages.success(self.request, 'Запись успешно обновлена.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Редактирование записи'
        context['submit_label'] = 'Сохранить'
        return context


class RecordDeleteView(DeleteView):
    model = CashFlowRecord
    template_name = 'cashflow/record_confirm_delete.html'
    success_url = reverse_lazy('cashflow:list')

    def form_valid(self, form):
        messages.success(self.request, 'Запись удалена.')
        return super().form_valid(form)
