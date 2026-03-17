from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
from django.utils.translation import gettext_lazy as _

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    # Admin panel ro'yxatida ko'rinadigan maydonlar
    list_display = ['username', 'phone_number', 'first_name', 'last_name', 'is_staff']
    
    fieldsets = UserAdmin.fieldsets + (
        (_('Qo\'shimcha ma\'lumotlar'), {'fields': ('phone_number',)}),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        (_('Qo\'shimcha ma\'lumotlar'), {'fields': ('phone_number', 'first_name', 'last_name')}),
    )