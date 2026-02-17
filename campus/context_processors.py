from datetime import date, timedelta
from django.db.models import Count, Q
from campus.models import Event, Attendance, Mark, Notification

def notification_context(request):
    if not request.user.is_authenticated:
        return {'notifications': []}
    
    notifications = []
    
    # 1. Ephemeral Notifications for Students
    if request.user.role == 'student':
        # Attendance Check (< 75%)
        subjects = Attendance.objects.filter(student=request.user).values('subject').annotate(
            total=Count('id'),
            present=Count('id', filter=Q(status='present'))
        )
        for sub in subjects:
            percentage = (sub['present'] / sub['total']) * 100 if sub['total'] > 0 else 0
            if percentage < 75:
                notifications.append({
                    'type': 'danger',
                    'icon': '⚠️',
                    'message': f"Low attendance in {sub['subject']} ({percentage:.1f}%)."
                })
                
        # Marks Check (Last 7 days)
        recent_marks = Mark.objects.filter(
            student=request.user, 
            date__gte=date.today() - timedelta(days=7)
        ).exists()
        if recent_marks:
            notifications.append({
                'type': 'info',
                'icon': '🎓',
                'message': "New assessment marks uploaded."
            })
            
        # Event Proximity Check (Today or Tomorrow)
        event_soon = Event.objects.filter(
            event_date__range=[date.today(), date.today() + timedelta(days=1)]
        ).exists()
        if event_soon:
            notifications.append({
                'type': 'warning',
                'icon': '📅',
                'message': "Upcoming event today/tomorrow!"
            })
    
    # 2. Add Persistent Notifications from Database for ALL roles
    persistent = Notification.objects.filter(user=request.user, is_read=False)
    for p in persistent:
        notifications.append({
            'id': p.id,
            'type': p.type,
            'icon': p.icon,
            'message': p.message,
            'persistent': True,
            'created_at': p.created_at
        })
    
    # Get dismissed notification messages from session (for ephemeral ones)
    dismissed = request.session.get('dismissed_notifications', [])
    
    # Filter out dismissed ephemeral notifications
    final_notifications = [n for n in notifications if n.get('persistent') or n['message'] not in dismissed]
    
    return {'notifications': final_notifications}
