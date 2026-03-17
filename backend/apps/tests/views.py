from rest_framework import generics
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Test, Science, Department
from .serializers import (
    TestListSerializer, 
    TestDetailSerializer, 
    ScienceSerializer, 
    DepartmentSerializer
)

class ScienceListView(generics.ListAPIView):
    queryset = Science.objects.all()
    serializer_class = ScienceSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class DepartmentListView(generics.ListAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        # Fan bo'yicha filter qilish imkoniyati: /api/departments/?science_slug=matematika
        queryset = Department.objects.all()
        science_slug = self.request.query_params.get('science_slug')
        if science_slug:
            queryset = queryset.filter(science__slug=science_slug)
        return queryset

class TestListView(generics.ListAPIView):
    queryset = Test.objects.all()
    serializer_class = TestListSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

class TestDetailView(generics.RetrieveAPIView):
    queryset = Test.objects.all()
    serializer_class = TestDetailSerializer
    lookup_field = 'slug' # ID o'rniga slug orqali qidirish uchun
    permission_classes = [IsAuthenticatedOrReadOnly]