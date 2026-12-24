from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.core.mail import send_mail
from django.utils.html import format_html
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('SajiloShram', {'fields': (
            'role', 'phone', 'nid_number', 'nid_photo',
            'nid_preview', 'approval_status',
        )}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('SajiloShram', {'fields': ('role', 'phone')}),
    )
    list_display = ('username', 'role', 'phone', 'approval_status', 'is_staff')
    list_filter = ('approval_status', 'role')
    readonly_fields = ('nid_preview',)
    actions = ['approve_users', 'reject_users']

    @admin.display(description='NID photo preview')
    def nid_preview(self, obj):
        if not obj.nid_photo:
            return '-'
        return format_html('<img src="{}" style="max-width:300px;">', obj.nid_photo.url)

    @admin.action(description='Approve selected users')
    def approve_users(self, request, queryset):
        count = 0
        for user in queryset.exclude(approval_status=User.ApprovalStatus.APPROVED):
            if user.nid_number and user.nid_photo and not user.email_check_required:
                user.approval_status = User.ApprovalStatus.APPROVED
                user.save(update_fields=['approval_status'])
                send_mail(
                    'SajiloShram account approved',
                    f'Namaste {user.username}, your account is approved. You can now log in.',
                    None,
                    [user.email],
                )
                count += 1
        self.message_user(request, f'{count} user(s) approved.')

    @admin.action(description='Reject selected users')
    def reject_users(self, request, queryset):
        count = queryset.filter(
            approval_status=User.ApprovalStatus.PENDING
        ).update(approval_status=User.ApprovalStatus.REJECTED)
        self.message_user(request, f'{count} user(s) rejected.')