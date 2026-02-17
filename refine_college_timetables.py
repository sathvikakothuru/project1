import os
import django
import random

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'CampusConnect.settings')
django.setup()

from campus.models import CustomUser, StaffTimetable
from campus.utils import create_default_staff_timetable

def refine_college_timetables():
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
        
        # Assign a varied slot_offset
        slot_offset = i % 6
        
        create_default_staff_timetable(staff, subject1=sub1, subject2=sub2, slot_offset=slot_offset)
        print(f"Assigned {sub1} & {sub2} (Offset {slot_offset}) to: {staff.username}")
        count += 1
        
    print(f"Finished. Refined college hours for {count} staff members.")

if __name__ == "__main__":
    refine_college_timetables()
