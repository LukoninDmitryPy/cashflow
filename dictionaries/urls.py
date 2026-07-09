from django.urls import path

from . import views

app_name = 'dictionaries'

urlpatterns = [
    path('', views.DictionaryHubView.as_view(), name='hub'),
    path('<str:kind>/create/', views.DictionaryCreateView.as_view(), name='create'),
    path('<str:kind>/<int:pk>/edit/', views.DictionaryUpdateView.as_view(), name='edit'),
    path('<str:kind>/<int:pk>/delete/', views.DictionaryDeleteView.as_view(), name='delete'),
]
