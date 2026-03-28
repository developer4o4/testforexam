from django.urls import path
from .views import (
    ScienceListView, 
    DepartmentListView, 
    TestListView, 
    TestDetailView,
    StartTestView,
    SubmitAnswerView,
    FinishTestView,
    ResultListView,
    CalculateResultView
)

urlpatterns = [
    # Science & Departments
    # path('sciences/', ScienceListView.as_view(), name='science-list'),
    # path('departments/', DepartmentListView.as_view(), name='department-list'),
    
    # Tests
    path('tests/', TestListView.as_view(), name='test-list'),
    path('tests/<slug:slug>/start/', StartTestView.as_view()),
    path('tests/answer/', SubmitAnswerView.as_view()),
    path('tests/<int:user_test_id>/finish/', FinishTestView.as_view()),

    # 🔥 yangi
    path('tests/<int:test_id>/calculate/', CalculateResultView.as_view()),

    path('results/', ResultListView.as_view()),
    path('tests/<slug:slug>/', TestDetailView.as_view(), name='test-detail'),
]