from django.contrib import admin
from .models import CustomUser, Event, Club, ClubMembership, FoodItem, FoodOrder, EventRegistration, Timetable, Attendance, Book, Mark

# Register your models here.
admin.site.register(CustomUser)

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_date', 'start_time', 'location', 'organizer', 'registration_fee']
    list_filter = ['event_date']
    search_fields = ['title', 'organizer', 'location']

@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name', 'description']

@admin.register(ClubMembership)
class ClubMembershipAdmin(admin.ModelAdmin):
    list_display = ['user', 'club', 'date_joined']
    list_filter = ['club', 'date_joined']
    search_fields = ['user__username', 'club__name']

@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'available']
    list_filter = ['category', 'available']
    search_fields = ['name', 'description']

@admin.register(FoodOrder)
class FoodOrderAdmin(admin.ModelAdmin):
    list_display = ['user', 'food_item', 'quantity', 'total_price', 'order_date', 'status']
    list_filter = ['status', 'order_date']
    search_fields = ['user__username', 'food_item__name']

@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ['student_name', 'event', 'roll_number', 'department', 'status', 'registration_date']
    list_filter = ['status', 'event', 'department', 'registration_date']
    search_fields = ['student_name', 'roll_number', 'email', 'event__title']
    readonly_fields = ['payment_screenshot', 'registration_date']

@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ['student', 'day', 'subject', 'start_time', 'end_time', 'faculty_name', 'room_number']
    list_filter = ['day', 'subject', 'faculty_name']
    search_fields = ['student__username', 'subject', 'faculty_name']

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'date', 'status', 'faculty_name']
    list_filter = ['status', 'subject', 'date']
    search_fields = ['student__username', 'subject']

@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'exam_type', 'marks_obtained', 'max_marks', 'percentage', 'grade', 'date', 'faculty_name')
    list_filter = ('exam_type', 'subject', 'date')
    search_fields = ('student__username', 'student__roll_number', 'subject', 'faculty_name')
    date_hierarchy = 'date'
    
    def percentage(self, obj):
        return f"{obj.percentage():.2f}%"
    
    def grade(self, obj):
        return obj.grade()

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'subject', 'added_date']
    list_filter = ['subject', 'added_date']
    search_fields = ['title', 'author', 'description']
