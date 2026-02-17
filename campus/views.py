from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.utils.decorators import method_decorator
from .models import CustomUser, Skill, Certification, Club, ClubMembership, LostItem, FoodItem, FoodOrder, Event, EventRegistration, Timetable, Attendance, Mark, Project, Achievement, Notification
from django.contrib import messages
from django.db.models import Q
from .utils import create_default_staff_timetable

def landing_view(request):
    """Landing page view - redirects authenticated users to their dashboard"""
    if request.user.is_authenticated:
        if request.user.role == 'staff':
            return redirect('staff_dashboard')
        elif request.user.role == 'canteen':
            return redirect('canteen_dashboard')
        else:
            return redirect('student_dashboard')
    return render(request, 'campus/landing.html')


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('email') # Use email as username
        email = request.POST.get('email')
        password = request.POST.get('password')
        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        role = request.POST.get('role')
        photo = request.FILES.get('photo')
        
        # Student-specific fields
        roll_number = request.POST.get('roll_number', '')
        department = request.POST.get('department', '')
        section = request.POST.get('section', '')
        
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return render(request, 'campus/register.html', {'hide_nav': True})
            
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=full_name,
            phone_number=phone,
            role=role,
            profile_photo=photo,
            roll_number=roll_number if role == 'student' else None,
            department=department if role == 'student' else None,
            section=section if role == 'student' else None,
        )
        
        # Auto-populate timetable for staff
        if role == 'staff':
            import random
            subject_pools = [
                ('Signals and Systems', 'Digital Electronics'),
                ('Electromagnetic Theory', 'Communication Systems'),
                ('VLSI Design', 'Microprocessors'),
                ('Control Systems', 'Embedded Systems'),
                ('Signals and Systems', 'Communication Systems'),
                ('Digital Electronics', 'VLSI Design')
            ]
            sub1, sub2 = random.choice(subject_pools)
            slot_offset = random.randint(0, 5)
            create_default_staff_timetable(user, subject1=sub1, subject2=sub2, slot_offset=slot_offset)
            
        messages.success(request, "Registration successful. Please login.")
        return redirect('login')
        
    return render(request, 'campus/register.html', {'hide_nav': True})

def login_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'staff':
            return redirect('staff_dashboard')
        elif request.user.role == 'canteen':
            return redirect('canteen_dashboard')
        else:
            return redirect('student_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role', 'student')
        
        # For students: username is roll_number, password is phone_number
        if role == 'student':
            try:
                user = CustomUser.objects.get(roll_number=username, role='student')
                if user.phone_number == password:
                    login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                    messages.success(request, f'Welcome back, {user.first_name}!')
                    return redirect('student_dashboard')
                else:
                    messages.error(request, 'Invalid roll number or phone number.')
            except CustomUser.DoesNotExist:
                messages.error(request, 'Invalid roll number or phone number.')
            except CustomUser.MultipleObjectsReturned:
                messages.error(request, 'Multiple accounts found with this roll number. Please contact administrator.')
        
        # For staff and canteen: username is email, password is actual password
        else:
            user = authenticate(request, username=username, password=password)
            if user is not None:
                if user.role == role:
                    login(request, user)
                    request.session.set_expiry(0)  # Expire on browser close
                    messages.success(request, f'Welcome back, {user.first_name}!')
                    if role == 'staff':
                        return redirect('staff_dashboard')
                    else:
                        return redirect('canteen_dashboard')
                else:
                    messages.error(request, f'Incorrect role selected for this account.')
            else:
                messages.error(request, 'Invalid email or password.')
            
    return render(request, 'campus/login.html', {'hide_nav': True})

def logout_view(request):
    logout(request)
    request.session.flush()
    return redirect('landing')

@login_required
@never_cache
def student_dashboard(request):
    if request.user.role != 'student':
        if request.user.role == 'staff':
            return redirect('staff_dashboard')
        elif request.user.role == 'canteen':
            return redirect('canteen_dashboard')
    
    from datetime import date
    from campus.models import Event, Project, FoodOrder
    
    # Upcoming events (today and future)
    upcoming_events = Event.objects.filter(event_date__gte=date.today())[:6]

    # Content for the new projects section
    recent_projects = Project.objects.filter(user=request.user).order_by('-date_created')[:3]

    # Recent food orders for verification
    recent_orders = FoodOrder.objects.filter(user=request.user).order_by('-order_date')[:3]
    
    # All marks for the history section
    all_marks = Mark.objects.filter(student=request.user).order_by('-date')
    
    context = {
        'user': request.user,
        'upcoming_events': upcoming_events,
        'recent_projects': recent_projects,
        'all_marks': all_marks,
        'recent_orders': recent_orders,
    }
    return render(request, 'campus/student_dashboard.html', context)

@login_required
def student_marks_view(request):
    """View for students to see their own marks"""
    if request.user.role != 'student':
        messages.error(request, 'Access denied. Students only.')
        return redirect('staff_dashboard')
    
    # Get one midterm mark per subject for the logged-in student
    all_midterm_marks = Mark.objects.filter(student=request.user, exam_type='midterm').order_by('-date')
    subject_marks = {}
    for m in all_midterm_marks:
        if m.subject not in subject_marks:
            subject_marks[m.subject] = m
    marks = list(subject_marks.values())
    
    # Calculate statistics
    from django.db.models import Avg, Count
    total_marks = len(marks)
    
    # Average percentage across all exams
    if total_marks > 0:
        total_obtained = sum([float(m.marks_obtained) for m in marks])
        total_max = sum([float(m.max_marks) for m in marks])
        overall_percentage = (total_obtained / total_max * 100) if total_max > 0 else 0
    else:
        overall_percentage = 0
    
    # Subject-wise statistics
    subject_stats = {}
    for mark in marks:
        if mark.subject not in subject_stats:
            subject_stats[mark.subject] = {
                'marks': [],
                'total_obtained': 0,
                'total_max': 0
            }
        subject_stats[mark.subject]['marks'].append(mark)
        subject_stats[mark.subject]['total_obtained'] += float(mark.marks_obtained)
        subject_stats[mark.subject]['total_max'] += float(mark.max_marks)
    
    # Calculate subject averages
    for subject in subject_stats:
        stats = subject_stats[subject]
        stats['percentage'] = (stats['total_obtained'] / stats['total_max'] * 100) if stats['total_max'] > 0 else 0
        stats['count'] = len(stats['marks'])
    
    context = {
        'marks': marks,
        'total_marks': total_marks,
        'overall_percentage': round(overall_percentage, 2),
        'subject_stats': subject_stats,
    }
    return render(request, 'campus/student_marks.html', context)


@login_required
@never_cache
def staff_dashboard(request):
    if request.user.role != 'staff':
        if request.user.role == 'student':
            return redirect('student_dashboard')
        elif request.user.role == 'canteen':
            return redirect('canteen_dashboard')
            
    from datetime import date
    from .models import StaffTimetable, Event, FoodOrder
    
    # Auto-populate for existing staff if they have no entries
    if not StaffTimetable.objects.filter(staff=request.user).exists():
        import random
        subject_pools = [
            ('Signals and Systems', 'Digital Electronics'),
            ('Electromagnetic Theory', 'Communication Systems'),
            ('VLSI Design', 'Microprocessors'),
            ('Control Systems', 'Embedded Systems'),
            ('Signals and Systems', 'Communication Systems'),
            ('Digital Electronics', 'VLSI Design')
        ]
        sub1, sub2 = random.choice(subject_pools)
        slot_offset = random.randint(0, 5)
        create_default_staff_timetable(request.user, subject1=sub1, subject2=sub2, slot_offset=slot_offset)
        
    # Get upcoming events (today and future)
    upcoming_events = Event.objects.filter(event_date__gte=date.today())[:6]
    
    # Recent food orders for verification
    recent_orders = FoodOrder.objects.filter(user=request.user).order_by('-order_date')[:3]
    
    context = {
        'user': request.user,
        'upcoming_events': upcoming_events,
        'recent_orders': recent_orders,
    }
    return render(request, 'campus/staff_dashboard.html', context)

from .forms import FoodItemForm

@login_required
@never_cache
def canteen_dashboard(request):
    if request.user.role != 'canteen':
        if request.user.role == 'student':
            return redirect('student_dashboard')
        elif request.user.role == 'staff':
            return redirect('staff_dashboard')
            
    ongoing_orders = FoodOrder.objects.filter(status__in=['pending', 'accepted', 'preparing', 'ready']).order_by('-order_date')
    previous_orders = FoodOrder.objects.filter(status='delivered').order_by('-order_date')
    
    # Food Menu for Canteen Staff
    categories = FoodItem.CATEGORY_CHOICES
    selected_category = request.GET.get('category', 'all')
    active_tab = request.GET.get('tab', 'ongoing')
    
    if selected_category == 'all':
        food_items = FoodItem.objects.all().order_by('category', 'name')
    else:
        food_items = FoodItem.objects.filter(category=selected_category).order_by('name')
    
    return render(request, 'campus/canteen_dashboard.html', {
        'ongoing_orders': ongoing_orders,
        'previous_orders': previous_orders,
        'food_items': food_items,
        'categories': categories,
        'selected_category': selected_category,
        'active_tab': active_tab,
        'title': 'Canteen Dashboard'
    })


@login_required
def canteen_previous_orders(request):
    if request.user.role != 'canteen':
        return redirect('landing')
        
    previous_orders = FoodOrder.objects.filter(status='delivered').order_by('-order_date')
    
    return render(request, 'campus/canteen_previous_orders.html', {
        'previous_orders': previous_orders,
        'title': 'Previous Orders'
    })

@login_required
def update_order_status(request, order_id):
    if request.user.role != 'canteen':
        return redirect('landing')
    
    order = get_object_or_404(FoodOrder, id=order_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(FoodOrder.STATUS_CHOICES):
            old_status = order.status
            order.status = new_status
            order.save()
            
            # Notify the user about status change
            if new_status != old_status:
                msg = f"Your order #{order.id} ({order.food_item.name}) is now {new_status.title()}."
                icon = '👨‍🍳'
                notify_type = 'info'
                
                if new_status == 'accepted':
                    msg = f"Your order #{order.id} has been accepted!"
                    icon = '✅'
                    notify_type = 'success'
                elif new_status == 'ready':
                    msg = f"Your order #{order.id} is ready for pickup! 🍱"
                    icon = '🍱'
                    notify_type = 'success'
                elif new_status == 'delivered':
                    msg = f"Your order #{order.id} has been delivered. Enjoy your meal!"
                    icon = '🍽️'
                    notify_type = 'success'
                
                Notification.objects.create(
                    user=order.user,
                    message=msg,
                    type=notify_type,
                    icon=icon,
                    redirect_url='/food/my-orders/'
                )
            
            messages.success(request, f"Order #{order.id} status updated to {new_status.title()}.")
            
            # Check if this is an AJAX request
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({
                    'success': True,
                    'order_id': order.id,
                    'new_status': new_status,
                    'message': f"Order #{order.id} status updated to {new_status.title()}."
                })
    
    return redirect('canteen_dashboard')

@login_required
def notifications_view(request):
    if request.user.role != 'student':
        return redirect('staff_dashboard')
    
    # Notifications are already in context via context_processors.notification_context
    return render(request, 'campus/notifications.html', {
        'title': 'All Notifications'
    })

@login_required
def dismiss_notification(request):
    message = request.GET.get('message')
    notification_id = request.GET.get('id')
    
    if notification_id:
        # Handle persistent notification
        notification = get_object_or_404(Notification, id=notification_id, user=request.user)
        notification.is_read = True
        notification.save()
    elif message:
        # Handle ephemeral session-based notification
        dismissed = request.session.get('dismissed_notifications', [])
        if message not in dismissed:
            dismissed.append(message)
            request.session['dismissed_notifications'] = dismissed
            request.session.modified = True
            
    return redirect(request.META.get('HTTP_REFERER', 'notifications'))

@login_required
def dismiss_all_notifications(request):
    # Dismiss persistent ones
    Notification.objects.filter(user=request.user).update(is_read=True)
    
    # Dismiss ephemeral ones
    from campus.context_processors import notification_context
    notifications = notification_context(request)['notifications']
    
    dismissed = request.session.get('dismissed_notifications', [])
    for n in notifications:
        if not n.get('persistent') and n['message'] not in dismissed:
            dismissed.append(n['message'])
    
    request.session['dismissed_notifications'] = dismissed
    request.session.modified = True
    
    return redirect('notifications')

@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        user.first_name = request.POST.get('full_name')
        user.phone_number = request.POST.get('phone')
        user.year_of_study = request.POST.get('year_of_study')
        if request.FILES.get('photo'):
            user.profile_photo = request.FILES.get('photo')
        user.save()
        messages.success(request, "Profile updated successfully.")
    
    return render(request, 'campus/profile.html')

@login_required
def skills_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        Skill.objects.create(user=request.user, name=name)
        messages.success(request, "Skill added.")
    
    skills = Skill.objects.filter(user=request.user)
    return render(request, 'campus/skills.html', {'skills': skills})

@login_required
def certifications_view(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        org = request.POST.get('organization')
        date = request.POST.get('date')
        cert_file = request.FILES.get('file')
        Certification.objects.create(
            user=request.user, title=title, 
            issuing_organization=org, date_issued=date, 
            certificate_file=cert_file
        )
        messages.success(request, "Certification added.")
        
    certs = Certification.objects.filter(user=request.user)
    return render(request, 'campus/certifications.html', {'certs': certs})

@login_required
def projects_view(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        desc = request.POST.get('description')
        link = request.POST.get('link')
        img = request.FILES.get('image')
        technologies = request.POST.get('technologies')
        team = request.POST.get('team')
        guide = request.POST.get('guide')
        
        # New fields
        project_type = request.POST.get('project_type')
        duration = request.POST.get('duration')

        Project.objects.create(
            user=request.user, title=title, 
            description=desc, link=link, image=img,
            technologies_used=technologies,
            team_members=team,
            guide_name=guide,
            project_type=project_type,
            duration=duration
        )
        messages.success(request, "Project added.")
    
    projects = Project.objects.filter(user=request.user)
    return render(request, 'campus/projects.html', {'projects': projects})

@login_required
def all_projects_view(request):
    projects = Project.objects.all().order_by('-date_created')
    return render(request, 'campus/campus_projects_gallery.html', {'projects': projects})

@login_required
def achievements_view(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        desc = request.POST.get('description')
        date = request.POST.get('date')
        Achievement.objects.create(
            user=request.user, title=title, 
            description=desc, date_earned=date
        )
        messages.success(request, "Achievement added.")
    
    achievements = Achievement.objects.filter(user=request.user)
    return render(request, 'campus/achievements.html', {'achievements': achievements})

@login_required
def portfolio_view(request, username):
    """Public portfolio view accessible by others"""
    profile_user = get_object_or_404(CustomUser, username=username)
    
    context = {
        'profile_user': profile_user,
        'skills': profile_user.skills.all(),
        'certifications': profile_user.certifications.all(),
        'projects': profile_user.projects.all(),
        'achievements': profile_user.achievements.all(),
        'clubs': profile_user.clubs_joined.all(),
    }
    return render(request, 'campus/portfolio.html', context)

@login_required
def clubs_view(request):
    clubs = Club.objects.all()
    return render(request, 'campus/clubs.html', {'clubs': clubs})

@login_required
def club_detail(request, club_id):
    club = get_object_or_404(Club, id=club_id)
    is_member = club.members.filter(id=request.user.id).exists()
    return render(request, 'campus/club_detail.html', {'club': club, 'is_member': is_member})

@login_required
def join_club(request, club_id):
    club = get_object_or_404(Club, id=club_id)
    
    # Check if already a member
    if club.members.filter(id=request.user.id).exists():
        messages.info(request, f"You are already a member of {club.name}!")
        return redirect('club_detail', club_id=club_id)
    
    if request.method == 'POST':
        # Get form data
        reason = request.POST.get('reason_for_joining', '')
        skills = request.POST.get('skills_to_contribute', '')
        availability = request.POST.get('availability', 'both')
        
        # Create membership with registration details
        ClubMembership.objects.create(
            user=request.user,
            club=club,
            reason_for_joining=reason,
            skills_to_contribute=skills,
            availability=availability
        )
        
        messages.success(request, f"Successfully joined {club.name}! Welcome aboard!")
        return redirect('club_detail', club_id=club_id)
    
    # GET request - show the registration form page
    return render(request, 'campus/join_club.html', {'club': club})

@login_required
def lost_items_view(request):
    items = LostItem.objects.all().order_by('-date_posted')
    return render(request, 'campus/lost_items.html', {'items': items})

@login_required
def add_lost_item(request):
    if request.method == 'POST':
        LostItem.objects.create(
            item_name=request.POST.get('name'),
            description=request.POST.get('description'),
            location_found=request.POST.get('location'),
            date_found=request.POST.get('date'),
            contact_info=request.POST.get('contact'),
            image=request.FILES.get('image'),
            uploader=request.user
        )
        messages.success(request, "Lost item posted.")
        return redirect('lost_items')
    return render(request, 'campus/add_lost_item.html')

@login_required
def food_menu(request):
    categories = FoodItem.CATEGORY_CHOICES
    selected_category = request.GET.get('category', 'all')
    
    if selected_category == 'all':
        food_items = FoodItem.objects.all()
    else:
        food_items = FoodItem.objects.filter(category=selected_category)
    
    return render(request, 'campus/food_menu.html', {
        'food_items': food_items,
        'categories': categories,
        'selected_category': selected_category
    })

@login_required
def place_order(request, food_id):
    food_item = get_object_or_404(FoodItem, id=food_id)
    
    # Backend check for availability
    if not food_item.available:
        messages.error(request, f"Sorry, {food_item.name} is currently not available for ordering.")
        return redirect('food_menu')

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        payment_method = request.POST.get('payment_method', 'upi')
        transaction_id = request.POST.get('transaction_id')

        if not transaction_id:
            messages.error(request, "UPI Transaction ID is required to place an order.")
            return render(request, 'campus/place_order.html', {'food_item': food_item})

        total = food_item.price * quantity
        
        # Generate Globally Unique Token Number
        from django.db.models import Max
        
        # Get the maximum token number across ALL orders (not just today)
        max_token = FoodOrder.objects.aggregate(Max('token_number'))['token_number__max']
        
        token_number = 1
        if max_token:
            token_number = max_token + 1
            
        order = FoodOrder.objects.create(
            user=request.user,
            food_item=food_item,
            quantity=quantity,
            total_price=total,
            payment_method=payment_method,
            transaction_id=transaction_id,
            token_number=token_number
        )
        
        # Notify Canteen Staff
        canteen_staff = CustomUser.objects.filter(role='canteen')
        for staff in canteen_staff:
            Notification.objects.create(
                user=staff,
                message=f"New Order #{order.id}: {quantity} x {food_item.name} from {request.user.first_name}",
                type='info',
                icon='🍔',
                redirect_url='/canteen/dashboard/'
            )
            
        messages.success(request, f"Order placed for {quantity} x {food_item.name}!")
        return redirect('my_orders')
    
    return render(request, 'campus/place_order.html', {'food_item': food_item})

@login_required
def register_for_event(request, event_id):
    """Handle event registration for students"""
    if request.user.role != 'student':
        messages.error(request, 'Only students can register for events.')
        return redirect('staff_dashboard')
    
    event = get_object_or_404(Event, id=event_id)
    
    # Check if already registered
    if EventRegistration.objects.filter(event=event, student=request.user).exists():
        messages.warning(request, 'You have already registered for this event.')
        return redirect('student_dashboard')
    
    if request.method == 'POST':
        payment_screenshot = request.FILES.get('payment_screenshot')
        
        if not payment_screenshot:
            messages.error(request, 'Please upload payment screenshot.')
            return render(request, 'campus/event_registration.html', {'event': event})
        
        # Create registration
        registration = EventRegistration.objects.create(
            event=event,
            student=request.user,
            student_name=request.user.first_name + ' ' + request.user.last_name,
            roll_number=request.user.roll_number or '',
            department=request.user.department or '',
            section=request.user.section or '',
            phone_number=request.user.phone_number or '',
            email=request.user.email,
            payment_screenshot=payment_screenshot,
        )
        
        messages.success(request, f'Successfully registered for {event.title}! Your registration is pending approval.')
        return redirect('student_dashboard')
    
    context = {
        'event': event,
        'user': request.user,
    }
    return render(request, 'campus/event_registration.html', context)

@login_required
def my_orders(request):
    orders = FoodOrder.objects.filter(user=request.user).order_by('-order_date')
    return render(request, 'campus/my_orders.html', {'orders': orders})

@login_required
def attendance_view(request):
    """Display attendance records for the logged-in student"""
    if request.user.role != 'student':
        messages.error(request, 'Only students can view attendance.')
        return redirect('staff_dashboard')
    
    from campus.models import Attendance
    from datetime import date, timedelta
    from collections import defaultdict
    
    # Get attendance records for last 30 days
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    
    attendance_records = Attendance.objects.filter(
        student=request.user,
        date__gte=start_date,
        date__lte=end_date
    ).order_by('-date')
    
    # Group by date
    attendance_by_date = defaultdict(dict)
    for record in attendance_records:
        attendance_by_date[record.date][record.subject] = record.status
    
    # Get all unique subjects
    subjects = list(set([record.subject for record in attendance_records]))
    subjects.sort()
    
    # Prepare data for template
    attendance_data = []
    for attendance_date in sorted(attendance_by_date.keys(), reverse=True):
        day_data = {
            'date': attendance_date,
            'periods': [],
            'total': 0,
            'present': 0
        }
        
        for subject in subjects:
            status = attendance_by_date[attendance_date].get(subject, '-')
            day_data['periods'].append(status)
            if status == 'present':
                day_data['present'] += 1
            if status in ['present', 'absent']:
                day_data['total'] += 1
        
        attendance_data.append(day_data)
    
    context = {
        'attendance_data': attendance_data,
        'subjects': subjects,
        'user': request.user,
    }
    return render(request, 'campus/attendance.html', context)

@login_required
def timetable_view(request):
    """Display timetable for the logged-in student or staff"""
    from campus.models import Timetable
    from datetime import date, timedelta
    
    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
    timetable_by_day = {day: [] for day in days}
    
    if request.user.role == 'student':
        # Get timetable entries for the student
        entries = Timetable.objects.filter(student=request.user)
        for entry in entries:
            timetable_by_day[entry.day].append({
                'start_time': entry.start_time,
                'end_time': entry.end_time,
                'subject': entry.subject,
                'faculty_name': entry.faculty_name,
            })
    else:
        # Get timetable entries for the staff
        full_name = request.user.get_full_name() or request.user.username
        entries = Timetable.objects.filter(faculty_name__icontains=full_name).select_related('student')
        
        seen = set()
        for entry in entries:
            # Format class info as ECE-A, ECE-B, etc.
            dept = entry.student.department or "Electronics"
            section = entry.student.section or "A"
            display_dept = "ECE" if "elect" in dept.lower() else dept
            formatted_class = f"{display_dept}-{section}"
            
            # De-duplicate for staff (multiple students in same slot)
            slot_key = (entry.day, entry.start_time, entry.subject, formatted_class)
            if slot_key not in seen:
                seen.add(slot_key)
                timetable_by_day[entry.day].append({
                    'start_time': entry.start_time,
                    'end_time': entry.end_time,
                    'subject': entry.subject,
                    'class_info': formatted_class
                })
    
    # Calculate dates for current week
    today = date.today()
    current_weekday = today.weekday()  # 0=Monday, 6=Sunday
    monday = today - timedelta(days=current_weekday)
    
    # Create day data with dates
    days_with_dates = []
    for idx, day in enumerate(days):
        day_date = monday + timedelta(days=idx)
        days_with_dates.append({
            'name': day,
            'date': day_date,
            'entries': sorted(timetable_by_day[day], key=lambda x: x['start_time'])
        })
    
    context = {
        'days_with_dates': days_with_dates,
        'user': request.user,
    }
    return render(request, 'campus/timetable.html', context)

@login_required
def library_view(request):
    """Display library books"""
    from campus.models import Book
    
    # Get all books grouped by subject
    books = Book.objects.all()
    
    # Group books by subject
    books_by_subject = {}
    for book in books:
        subject = book.subject
        if subject not in books_by_subject:
            books_by_subject[subject] = []
        books_by_subject[subject].append(book)
    
    context = {
        'books_by_subject': books_by_subject,
        'all_books': books,
        'user': request.user,
    }
    return render(request, 'campus/library.html', context)

@login_required
def view_book_pdf(request, book_id):
    """View a book's PDF"""
    from campus.models import Book
    from django.http import FileResponse, Http404
    import os
    
    book = get_object_or_404(Book, id=book_id)
    
    # Check if PDF file exists
    if book.pdf_file:
        try:
            # Return the PDF file for viewing in browser
            response = FileResponse(book.pdf_file.open('rb'), content_type='application/pdf')
            response['Content-Disposition'] = f'inline; filename="{book.title}.pdf"'
            return response
        except FileNotFoundError:
            messages.error(request, 'PDF file not found.')
            return redirect('library')
    else:
        messages.error(request, 'No PDF file available for this book.')
        return redirect('library')

# ============= STUDENT MANAGEMENT VIEWS (STAFF ONLY) =============

@login_required
def student_list_view(request):
    """View list of all students with filtering options"""
    if request.user.role != 'staff':
        messages.error(request, 'Access denied. Staff only.')
        return redirect('student_dashboard')
    
    students = CustomUser.objects.filter(role='student').order_by('roll_number')
    
    # Filtering
    department = request.GET.get('department')
    section = request.GET.get('section')
    search = request.GET.get('search')
    
    if department:
        students = students.filter(department=department)
    if section:
        students = students.filter(section=section)
    if search:
        students = students.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(roll_number__icontains=search)
        )
    
    # Get unique departments and sections for filter dropdowns
    departments = CustomUser.objects.filter(role='student').values_list('department', flat=True).distinct()
    sections = CustomUser.objects.filter(role='student').values_list('section', flat=True).distinct()
    
    context = {
        'students': students,
        'departments': departments,
        'sections': sections,
        'selected_department': department,
        'selected_section': section,
        'search_query': search,
    }
    return render(request, 'campus/student_list.html', context)

@login_required
def student_detail_view(request, student_id):
    """View detailed information about a specific student"""
    if request.user.role != 'staff':
        messages.error(request, 'Access denied. Staff only.')
        return redirect('student_dashboard')
    
    student = get_object_or_404(CustomUser, id=student_id, role='student')
    
    # Get student's marks
    marks = Mark.objects.filter(student=student).order_by('-date')
    
    # Get student's attendance - calculate stats BEFORE slicing
    all_attendance = Attendance.objects.filter(student=student)
    
    # Calculate attendance statistics
    total_attendance = all_attendance.count()
    present_count = all_attendance.filter(status='present').count()
    attendance_percentage = (present_count / total_attendance * 100) if total_attendance > 0 else 0
    
    # Now get recent records for display
    attendance_records = all_attendance.order_by('-date')[:20]
    
    # Calculate average marks by subject
    from django.db.models import Avg
    subject_averages = Mark.objects.filter(student=student).values('subject').annotate(
        avg_percentage=Avg('marks_obtained') / Avg('max_marks') * 100
    )
    
    # Get student's skills and certifications
    skills = student.skills.all()
    certifications = student.certifications.all()
    
    # Get student's projects
    projects = Project.objects.filter(user=student).order_by('-date_created')
    
    context = {
        'student': student,
        'marks': marks,
        'attendance_records': attendance_records,
        'attendance_percentage': round(attendance_percentage, 2),
        'total_classes': total_attendance,
        'present_count': present_count,
        'absent_count': total_attendance - present_count,
        'subject_averages': subject_averages,
        'skills': skills,
        'certifications': certifications,
        'projects': projects,
    }
    return render(request, 'campus/student_detail.html', context)

@login_required
def add_marks_view(request):
    """Add marks for students"""
    if request.user.role != 'staff':
        messages.error(request, 'Access denied. Staff only.')
        return redirect('student_dashboard')
    
    if request.method == 'POST':
        student_id = request.POST.get('student')
        subject = request.POST.get('subject')
        exam_type = request.POST.get('exam_type')
        marks_obtained = request.POST.get('marks_obtained')
        max_marks = request.POST.get('max_marks')
        date = request.POST.get('date')
        remarks = request.POST.get('remarks', '')
        
        # Validation
        try:
            marks_obtained = float(marks_obtained)
            max_marks = float(max_marks)
            
            if marks_obtained < 0 or marks_obtained > max_marks:
                messages.error(request, 'Marks obtained must be between 0 and maximum marks.')
                return redirect('add_marks')
            
            student = CustomUser.objects.get(id=student_id, role='student')
            
            Mark.objects.create(
                student=student,
                subject=subject,
                exam_type=exam_type,
                marks_obtained=marks_obtained,
                max_marks=max_marks,
                date=date,
                faculty_name=request.user.get_full_name() or request.user.username,
                remarks=remarks
            )
            
            messages.success(request, f'Marks added successfully for {student.get_full_name()}!')
            return redirect('add_marks')
            
        except (ValueError, CustomUser.DoesNotExist) as e:
            messages.error(request, 'Invalid input. Please check your data.')
            return redirect('add_marks')
    
    # GET request
    students = CustomUser.objects.filter(role='student').order_by('roll_number')
    
    # Get unique subjects from timetable
    subjects = Timetable.objects.values_list('subject', flat=True).distinct()
    
    context = {
        'students': students,
        'subjects': subjects,
        'exam_types': Mark.EXAM_TYPE_CHOICES,
    }
    return render(request, 'campus/add_marks.html', context)

@login_required
def add_attendance_view(request):
    """Mark attendance for a class"""
    if request.user.role != 'staff':
        messages.error(request, 'Access denied. Staff only.')
        return redirect('student_dashboard')
    
    if request.method == 'POST':
        subject = request.POST.get('subject')
        date = request.POST.get('date')
        student_ids = request.POST.getlist('students')
        
        # Get all students
        all_students = CustomUser.objects.filter(role='student')
        
        # Mark attendance
        for student in all_students:
            status = 'present' if str(student.id) in student_ids else 'absent'
            
            # Update or create attendance record
            Attendance.objects.update_or_create(
                student=student,
                subject=subject,
                date=date,
                defaults={
                    'status': status,
                    'faculty_name': request.user.get_full_name() or request.user.username
                }
            )
        
        messages.success(request, f'Attendance marked successfully for {subject} on {date}!')
        return redirect('add_attendance')
    
    # GET request
    students = CustomUser.objects.filter(role='student').order_by('roll_number')
    subjects = Timetable.objects.values_list('subject', flat=True).distinct()
    
    from datetime import date
    today = date.today()
    
    context = {
        'students': students,
        'subjects': subjects,
        'today': today,
    }
    return render(request, 'campus/add_attendance.html', context)

@login_required
def attendance_report_view(request):
    """View attendance reports and statistics"""
    if request.user.role != 'staff':
        messages.error(request, 'Access denied. Staff only.')
        return redirect('student_dashboard')
    
    # Get filter parameters
    subject = request.GET.get('subject')
    student_id = request.GET.get('student')
    
    # Base query
    attendance_records = Attendance.objects.all()
    
    if subject:
        attendance_records = attendance_records.filter(subject=subject)
    if student_id:
        attendance_records = attendance_records.filter(student_id=student_id)
    
    # Calculate statistics by student
    from django.db.models import Count, Q
    student_stats = CustomUser.objects.filter(role='student').annotate(
        total_classes=Count('attendance_records', filter=Q(attendance_records__subject=subject) if subject else Q()),
        present_count=Count('attendance_records', filter=Q(attendance_records__status='present', attendance_records__subject=subject) if subject else Q(attendance_records__status='present')),
    ).order_by('roll_number')
    
    # Add percentage to each student
    for student in student_stats:
        if student.total_classes > 0:
            student.attendance_percentage = round((student.present_count / student.total_classes) * 100, 2)
        else:
            student.attendance_percentage = 0
    
    subjects = Timetable.objects.values_list('subject', flat=True).distinct()
    students = CustomUser.objects.filter(role='student').order_by('roll_number')
    
    context = {
        'student_stats': student_stats,
        'subjects': subjects,
        'students': students,
        'selected_subject': subject,
        'selected_student': student_id,
        'attendance_records': attendance_records.order_by('-date')[:50],
    }
    return render(request, 'campus/attendance_report.html', context)


# Staff Timetable CRUD Views
@login_required
def staff_timetable_view(request):
    """Display all timetable entries for the logged-in staff member"""
    if request.user.role != 'staff':
        messages.error(request, 'Access denied. Staff only.')
        return redirect('student_dashboard')
    
    from .models import StaffTimetable
    
    # Get all timetable entries for the logged-in staff
    timetable_entries = StaffTimetable.objects.filter(staff=request.user).order_by('day', 'start_time')
    
    # Define day order for proper sorting
    day_order = {'monday': 1, 'tuesday': 2, 'wednesday': 3, 'thursday': 4, 'friday': 5, 'saturday': 6}
    timetable_entries = sorted(timetable_entries, key=lambda x: (day_order.get(x.day, 7), x.start_time))
    
    context = {
        'timetable_entries': timetable_entries,
    }
    return render(request, 'campus/staff_timetable.html', context)


@login_required
def add_staff_timetable(request):
    """Handle creation of new timetable entries"""
    if request.user.role != 'staff':
        messages.error(request, 'Access denied. Staff only.')
        return redirect('student_dashboard')
    
    from .models import StaffTimetable
    
    if request.method == 'POST':
        day = request.POST.get('day')
        class_name = request.POST.get('class_name')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        subject = request.POST.get('subject')
        
        # Create new timetable entry
        StaffTimetable.objects.create(
            staff=request.user,
            day=day,
            class_name=class_name,
            start_time=start_time,
            end_time=end_time,
            subject=subject
        )
        
        messages.success(request, 'Timetable entry added successfully!')
        return redirect('staff_timetable')
    
    # GET request - display form
    context = {
        'form_title': 'Add Timetable Entry',
        'submit_url': 'add_staff_timetable',
    }
    return render(request, 'campus/staff_timetable_form.html', context)


@login_required
def edit_staff_timetable(request, id):
    """Handle editing of existing timetable entries"""
    if request.user.role != 'staff':
        messages.error(request, 'Access denied. Staff only.')
        return redirect('student_dashboard')
    
    from .models import StaffTimetable
    
    # Get the entry and verify it belongs to the logged-in staff
    entry = get_object_or_404(StaffTimetable, id=id, staff=request.user)
    
    if request.method == 'POST':
        entry.day = request.POST.get('day')
        entry.class_name = request.POST.get('class_name')
        entry.start_time = request.POST.get('start_time')
        entry.end_time = request.POST.get('end_time')
        entry.subject = request.POST.get('subject')
        entry.save()
        
        messages.success(request, 'Timetable entry updated successfully!')
        return redirect('staff_timetable')
    
    # GET request - display pre-filled form
    context = {
        'form_title': 'Edit Timetable Entry',
        'submit_url': 'edit_staff_timetable',
        'entry': entry,
    }
    return render(request, 'campus/staff_timetable_form.html', context)


@login_required
def delete_staff_timetable(request, id):
    """Handle deletion of timetable entries"""
    if request.user.role != 'staff':
        messages.error(request, 'Access denied. Staff only.')
        return redirect('student_dashboard')
    
    from .models import StaffTimetable
    
    # Get the entry and verify it belongs to the logged-in staff
    entry = get_object_or_404(StaffTimetable, id=id, staff=request.user)
    entry.delete()
    
    messages.success(request, 'Timetable entry deleted successfully!')
    return redirect('staff_timetable')

@login_required
def add_food_item(request):
    if request.user.role != 'canteen':
        return redirect('landing')
    
    if request.method == 'POST':
        form = FoodItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "New food item added successfully!")
            return redirect('canteen_dashboard')
    else:
        form = FoodItemForm()
    
    return render(request, 'campus/add_food_item.html', {
        'form': form,
        'title': 'Add New Food Item'
    })

@login_required
def edit_food_item(request, item_id):
    if request.user.role != 'canteen':
        return redirect('landing')
    
    item = get_object_or_404(FoodItem, id=item_id)
    if request.method == 'POST':
        form = FoodItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, f"{item.name} updated successfully!")
            return redirect('canteen_dashboard')
    else:
        form = FoodItemForm(instance=item)
    
    return render(request, 'campus/add_food_item.html', {
        'form': form,
        'item': item,
        'title': f'Edit {item.name}'
    })

@login_required
def delete_food_item(request, item_id):
    if request.user.role != 'canteen':
        return redirect('landing')
    
    if request.method == 'POST':
        item = get_object_or_404(FoodItem, id=item_id)
        item.delete()
        messages.success(request, "Food item removed from menu.")
    
    return redirect('canteen_dashboard')

@login_required
def toggle_food_availability(request, item_id):
    if request.user.role != 'canteen':
        return redirect('landing')
    
    item = get_object_or_404(FoodItem, id=item_id)
    item.available = not item.available
    item.save()
    
    status = "Available" if item.available else "Unavailable"
    messages.info(request, f"{item.name} is now {status}.")
    
    return redirect('canteen_dashboard')
