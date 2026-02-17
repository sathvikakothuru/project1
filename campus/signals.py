from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser, Timetable
from datetime import time


@receiver(post_save, sender=CustomUser)
def create_student_timetable(sender, instance, created, **kwargs):
    """
    Automatically create timetable for newly registered students
    """
    # Only create timetable for new students
    if created and instance.role == 'student':
        # ECE subjects and faculty
        subjects_data = [
            {'subject': 'Signals and Systems', 'faculty': 'Dr. Rajesh Kumar', 'room': 'ECE-101'},
            {'subject': 'Digital Electronics', 'faculty': 'Prof. Anita Sharma', 'room': 'ECE-102'},
            {'subject': 'Electromagnetic Theory', 'faculty': 'Dr. Suresh Patel', 'room': 'ECE-103'},
            {'subject': 'Communication Systems', 'faculty': 'Prof. Meena Iyer', 'room': 'ECE-104'},
            {'subject': 'VLSI Design', 'faculty': 'Dr. Vikram Singh', 'room': 'ECE-105'},
            {'subject': 'Microprocessors', 'faculty': 'Prof. Priya Reddy', 'room': 'ECE-106'},
            {'subject': 'Control Systems', 'faculty': 'Dr. Amit Verma', 'room': 'ECE-107'},
            {'subject': 'Embedded Systems', 'faculty': 'Prof. Kavita Nair', 'room': 'ECE-108'},
        ]
        
        # Time slots (6 periods per day)
        time_slots = [
            (time(9, 40), time(10, 40)),   # Period 1
            (time(10, 40), time(11, 40)),  # Period 2
            (time(11, 40), time(12, 40)),  # Period 3
            # Lunch: 12:40 PM - 1:20 PM
            (time(13, 20), time(14, 20)),  # Period 4
            (time(14, 20), time(15, 20)),  # Period 5
            (time(15, 20), time(16, 20)),  # Period 6
        ]
        
        # Days
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
        
        # Create timetable entries
        subject_index = 0
        for day in days:
            for i in range(6):  # 6 classes per day
                subject_data = subjects_data[subject_index % len(subjects_data)]
                start_time, end_time = time_slots[i]
                
                Timetable.objects.create(
                    student=instance,
                    day=day,
                    subject=subject_data['subject'],
                    start_time=start_time,
                    end_time=end_time,
                    room_number=subject_data['room'],
                    faculty_name=subject_data['faculty']
                )
                
                subject_index += 1
