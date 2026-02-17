from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_view, name='landing'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('staff/dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('canteen/dashboard/', views.canteen_dashboard, name='canteen_dashboard'),
    path('canteen/order/update-status/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path('canteen/previous-orders/', views.canteen_previous_orders, name='canteen_previous_orders'),
    path('profile/', views.profile_view, name='profile'),
    path('skills/', views.skills_view, name='skills'),
    path('certifications/', views.certifications_view, name='certifications'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/dismiss/', views.dismiss_notification, name='dismiss_notification'),
    path('notifications/dismiss-all/', views.dismiss_all_notifications, name='dismiss_all_notifications'),
    path('clubs/', views.clubs_view, name='clubs'),
    path('clubs/<int:club_id>/', views.club_detail, name='club_detail'),
    path('clubs/<int:club_id>/join/', views.join_club, name='join_club'),
    path('lost-items/', views.lost_items_view, name='lost_items'),
    path('lost-items/add/', views.add_lost_item, name='add_lost_item'),
    path('food/', views.food_menu, name='food_menu'),
    path('food/order/<int:food_id>/', views.place_order, name='place_order'),
    path('food/my-orders/', views.my_orders, name='my_orders'),
    path('events/<int:event_id>/register/', views.register_for_event, name='register_for_event'),
    path('attendance/', views.attendance_view, name='attendance'),
    path('timetable/', views.timetable_view, name='timetable'),
    path('library/', views.library_view, name='library'),
    path('library/book/<int:book_id>/', views.view_book_pdf, name='view_book_pdf'),
    path('student/marks/', views.student_marks_view, name='student_marks'),
    path('projects/', views.projects_view, name='projects'),
    path('projects/all/', views.all_projects_view, name='all_projects'),
    path('achievements/', views.achievements_view, name='achievements'),
    path('portfolio/<str:username>/', views.portfolio_view, name='portfolio'),
    
    # Student Management (Staff Only)
    path('staff/students/', views.student_list_view, name='student_list'),
    path('staff/students/<int:student_id>/', views.student_detail_view, name='student_detail'),
    path('staff/marks/add/', views.add_marks_view, name='add_marks'),
    path('staff/attendance/add/', views.add_attendance_view, name='add_attendance'),
    path('staff/attendance/report/', views.attendance_report_view, name='attendance_report'),
    
    # Staff Timetable CRUD
    path('staff/timetable/', views.staff_timetable_view, name='staff_timetable'),
    path('staff/timetable/add/', views.add_staff_timetable, name='add_staff_timetable'),
    path('staff/timetable/edit/<int:id>/', views.edit_staff_timetable, name='edit_staff_timetable'),
    path('staff/timetable/delete/<int:id>/', views.delete_staff_timetable, name='delete_staff_timetable'),
    
    # Canteen Menu Management
    path('canteen/food/add/', views.add_food_item, name='add_food_item'),
    path('canteen/food/edit/<int:item_id>/', views.edit_food_item, name='edit_food_item'),
    path('canteen/food/delete/<int:item_id>/', views.delete_food_item, name='delete_food_item'),
    path('canteen/food/toggle-availability/<int:item_id>/', views.toggle_food_availability, name='toggle_food_availability'),
]
