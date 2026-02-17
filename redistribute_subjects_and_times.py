import os
import django
import random

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'CampusConnect.settings')
django.setup()

from campus.models import CustomUser, StaffTimetable
from campus.utils import create_default_staff_timetable

def redistribute_subjects_and_times():
    staff_users = CustomUser.objects.filter(role='staff').order_by('id')
    
    subjects = [
        ('Signals and Systems', 'Digital Electronics'),
        ('Electromagnetic Theory', 'Communication Systems'),
        ('VLSI Design', 'Microprocessors'),
        ('Control Systems', 'Embedded Systems'),
        ('Signals and Systems', 'Communication Systems'),
        ('Digital Electronics', 'VLSI Design'),
        ('Microprocessors', 'Embedded Systems'),
        ('Control Systems', 'Digital Electronics')
    ]
    
    count = 0
    for i, staff in enumerate(staff_users):
        # Clear existing entries
        StaffTimetable.objects.filter(staff=staff).delete()
        
        # Get a unique pair of subjects
        sub1, sub2 = subjects[i % len(subjects)]
        
        # Assign a varied shift (0, 1, or 2)
        shift = i % 3
        
        create_default_staff_timetable(staff, subject1=sub1, subject2=sub2, shift=shift)
        print(f"Assigned {sub1} & {sub2} (Shift {shift}) to: {staff.username}")
        count += 1
        
    print(f"Finished. Redistributed subjects and times for {count} staff members.")

if __name__ == "__main__":
    redistribute_subjects_and_times()
