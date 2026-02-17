from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('staff', 'Staff'),
        ('canteen', 'Canteen'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    profile_photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)
    
    # Student-specific fields
    roll_number = models.CharField(max_length=20, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    section = models.CharField(max_length=10, blank=True, null=True)
    
    YEAR_CHOICES = (
        ('1st Year', '1st Year'),
        ('2nd Year', '2nd Year'),
        ('3rd Year', '3rd Year'),
        ('4th Year', '4th Year'),
    )
    year_of_study = models.CharField(max_length=20, choices=YEAR_CHOICES, blank=True, null=True)
    
    def __str__(self):
        return f"{self.username} ({self.role})"

class Skill(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='skills')
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.name} - {self.user.username}"

class Certification(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='certifications')
    title = models.CharField(max_length=200)
    issuing_organization = models.CharField(max_length=200)
    certificate_file = models.FileField(upload_to='certificates/')
    date_issued = models.DateField()
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"

class Project(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=200)
    description = models.TextField()
    link = models.URLField(blank=True, null=True)
    image = models.ImageField(upload_to='project_images/', blank=True, null=True)
    technologies_used = models.CharField(max_length=200, blank=True, null=True, help_text="e.g., Python, Django, React")
    team_members = models.CharField(max_length=300, blank=True, null=True, help_text="Names of other team members")
    guide_name = models.CharField(max_length=100, blank=True, null=True, help_text="Faculty guide name")
    
    PROJECT_TYPE_CHOICES = (
        ('Mini Project', 'Mini Project'),
        ('Major Project', 'Major Project'),
        ('Hobby Project', 'Hobby Project'),
        ('Assignment', 'Assignment'),
    )
    project_type = models.CharField(max_length=50, choices=PROJECT_TYPE_CHOICES, default='Mini Project')
    duration = models.CharField(max_length=50, blank=True, null=True, help_text="e.g., 3 months")
    
    date_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.user.username}"

class Achievement(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='achievements')
    title = models.CharField(max_length=200)
    description = models.TextField()
    date_earned = models.DateField()

    def __str__(self):
        return f"{self.title} - {self.user.username}"

class Club(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='club_images/', blank=True, null=True)
    members = models.ManyToManyField(CustomUser, through='ClubMembership', related_name='clubs_joined')

    def __str__(self):
        return self.name

class ClubMembership(models.Model):
    AVAILABILITY_CHOICES = (
        ('weekdays', 'Weekdays'),
        ('weekends', 'Weekends'),
        ('both', 'Both'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    club = models.ForeignKey(Club, on_delete=models.CASCADE)
    reason_for_joining = models.TextField(blank=True, null=True)
    skills_to_contribute = models.CharField(max_length=200, blank=True, null=True)
    availability = models.CharField(max_length=20, choices=AVAILABILITY_CHOICES, default='both')
    date_joined = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'club')

class LostItem(models.Model):
    item_name = models.CharField(max_length=200)
    description = models.TextField()
    location_found = models.CharField(max_length=200)
    date_found = models.DateField()
    contact_info = models.CharField(max_length=200)
    image = models.ImageField(upload_to='lost_items/')
    uploader = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='uploaded_items')
    date_posted = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.item_name

class FoodItem(models.Model):
    CATEGORY_CHOICES = (
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch'),
        ('snacks', 'Snacks'),
        ('beverages', 'Beverages'),
    )
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2)  # Price in INR
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    image = models.ImageField(upload_to='food_items/', blank=True, null=True)
    available = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} - ₹{self.price}"

class FoodOrder(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('delivered', 'Delivered'),
    )
    PAYMENT_METHOD_CHOICES = (
        ('upi', 'UPI'),
    )
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='food_orders')
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHOD_CHOICES, default='upi')
    transaction_id = models.CharField(max_length=100, default='', blank=True, null=True, help_text="UPI Transaction ID")
    token_number = models.IntegerField(blank=True, null=True)
    order_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Token #{self.token_number} - {self.food_item.name}"

    @property
    def is_pending(self):
        return self.status == 'pending'

    @property
    def is_accepted(self):
        return self.status == 'accepted'

    @property
    def is_preparing(self):
        return self.status == 'preparing'

    @property
    def is_ready(self):
        return self.status == 'ready'

class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    event_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    location = models.CharField(max_length=200)
    organizer = models.CharField(max_length=200)
    organizer_phone = models.CharField(max_length=15, default='0000000000')
    registration_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    image = models.ImageField(upload_to='event_images/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['event_date', 'start_time']
    
    def __str__(self):
        return f"{self.title} - {self.event_date}"
    
    @property
    def is_upcoming(self):
        from datetime import date
        return self.event_date >= date.today()
    
    @property
    def is_today(self):
        from datetime import date
        return self.event_date == date.today()

class EventRegistration(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='event_registrations')
    student_name = models.CharField(max_length=200)
    roll_number = models.CharField(max_length=20)
    department = models.CharField(max_length=100)
    section = models.CharField(max_length=10)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField()
    payment_screenshot = models.ImageField(upload_to='event_payments/')
    registration_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    
    class Meta:
        ordering = ['-registration_date']
        unique_together = ['event', 'student']
    
    def __str__(self):
        return f"{self.student_name} - {self.event.title}"

class Timetable(models.Model):
    DAY_CHOICES = (
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
    )
    
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='timetable_entries')
    day = models.CharField(max_length=10, choices=DAY_CHOICES)
    subject = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room_number = models.CharField(max_length=20)
    faculty_name = models.CharField(max_length=100)
    
    class Meta:
        ordering = ['day', 'start_time']
    
    def __str__(self):
        return f"{self.student.username} - {self.day} - {self.subject}"

class StaffTimetable(models.Model):
    DAY_CHOICES = (
        ('monday', 'Monday'),
        ('tuesday', 'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday', 'Thursday'),
        ('friday', 'Friday'),
        ('saturday', 'Saturday'),
    )
    
    staff = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='staff_timetable_entries', limit_choices_to={'role': 'staff'})
    day = models.CharField(max_length=10, choices=DAY_CHOICES)
    class_name = models.CharField(max_length=50, help_text="e.g., ECE-A, CSE-B")
    start_time = models.TimeField()
    end_time = models.TimeField()
    subject = models.CharField(max_length=100)
    
    class Meta:
        ordering = ['day', 'start_time']
        verbose_name = 'Staff Timetable Entry'
        verbose_name_plural = 'Staff Timetable Entries'
    
    def __str__(self):
        return f"{self.staff.get_full_name()} - {self.day} - {self.subject} ({self.class_name})"
    
    def time_range(self):
        """Return formatted time range"""
        return f"{self.start_time.strftime('%I:%M %p')} - {self.end_time.strftime('%I:%M %p')}"

class Attendance(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='attendance_records')
    subject = models.CharField(max_length=100)
    date = models.DateField()
    status = models.CharField(max_length=10, choices=(('present', 'Present'), ('absent', 'Absent')))
    faculty_name = models.CharField(max_length=100)
    
    class Meta:
        ordering = ['-date']
        unique_together = ['student', 'subject', 'date']
    
    def __str__(self):
        return f"{self.student.username} - {self.subject} - {self.date} - {self.status}"

    @property
    def is_present(self):
        return self.status == 'present'

    @property
    def is_absent(self):
        return self.status == 'absent'

class Mark(models.Model):
    EXAM_TYPE_CHOICES = (
        ('internal', 'Internal Assessment'),
        ('midterm', 'Midterm Exam'),
        ('final', 'Final Exam'),
        ('assignment', 'Assignment'),
        ('quiz', 'Quiz'),
    )
    
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='marks')
    subject = models.CharField(max_length=100)
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPE_CHOICES)
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2)
    max_marks = models.DecimalField(max_digits=5, decimal_places=2)
    date = models.DateField()
    faculty_name = models.CharField(max_length=100)
    remarks = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Marks'
    
    def __str__(self):
        return f"{self.student.username} - {self.subject} - {self.exam_type} - {self.marks_obtained}/{self.max_marks}"
    
    def percentage(self):
        """Calculate percentage score"""
        if self.max_marks > 0:
            return (self.marks_obtained / self.max_marks) * 100
        return 0
    
    def grade(self):
        """Calculate letter grade based on percentage"""
        pct = self.percentage()
        if pct >= 90:
            return 'A+'
        elif pct >= 80:
            return 'A'
        elif pct >= 70:
            return 'B+'
        elif pct >= 60:
            return 'B'
        elif pct >= 50:
            return 'C'
        elif pct >= 40:
            return 'D'
        else:
            return 'F'


class Book(models.Model):
    SUBJECT_CHOICES = (
        ('Signals and Systems', 'Signals and Systems'),
        ('Digital Electronics', 'Digital Electronics'),
        ('Electromagnetic Theory', 'Electromagnetic Theory'),
        ('Communication Systems', 'Communication Systems'),
        ('VLSI Design', 'VLSI Design'),
        ('Microprocessors', 'Microprocessors'),
        ('Control Systems', 'Control Systems'),
        ('Embedded Systems', 'Embedded Systems'),
        ('General', 'General'),
    )
    
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    subject = models.CharField(max_length=100, choices=SUBJECT_CHOICES)
    description = models.TextField()
    pdf_file = models.FileField(upload_to='library_books/')
    cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True)
    added_date = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['subject', 'title']
    
    def __str__(self):
        return f"{self.title} by {self.author}"


class Notification(models.Model):
    TYPE_CHOICES = (
        ('info', 'Info'),
        ('success', 'Success'),
        ('warning', 'Warning'),
        ('danger', 'Danger'),
    )
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='persistent_notifications')
    message = models.TextField()
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='info')
    icon = models.CharField(max_length=10, default='🔔')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    redirect_url = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.message[:20]}"
