from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from cashflow.views import CashFlowRecordViewSet, category_options, subcategory_options
from dictionaries.views import (
    CategoryViewSet,
    StatusViewSet,
    SubcategoryViewSet,
    TransactionTypeViewSet,
)

router = DefaultRouter()
router.register('statuses', StatusViewSet)
router.register('types', TransactionTypeViewSet)
router.register('categories', CategoryViewSet, basename='category')
router.register('subcategories', SubcategoryViewSet, basename='subcategory')
router.register('records', CashFlowRecordViewSet, basename='record')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('cashflow.urls')),
    path('dictionaries/', include('dictionaries.urls')),
    path('api/', include(router.urls)),
    path('api/options/categories/', category_options, name='api-category-options'),
    path('api/options/subcategories/', subcategory_options, name='api-subcategory-options'),
]
