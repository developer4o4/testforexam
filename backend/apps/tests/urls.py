from django.urls import path
from .views import (
    ScienceListView, 
    DepartmentListView, 
    TestListView, 
    TestDetailView
)

urlpatterns = [
    # Science & Departments
    # path('sciences/', ScienceListView.as_view(), name='science-list'),
    # path('departments/', DepartmentListView.as_view(), name='department-list'),
    
    # Tests
    path('tests/', TestListView.as_view(), name='test-list'),
    path('tests/<slug:slug>/', TestDetailView.as_view(), name='test-detail'),
]