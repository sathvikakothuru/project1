import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'CampusConnect.settings')
django.setup()

from campus.models import CustomUser, StaffTimetable
from campus.utils import create_default_staff_timetable

def redistribute_subjects():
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
        
        create_default_staff_timetable(staff, subject1=sub1, subject2=sub2)
        print(f"Assigned {sub1} & {sub2} to: {staff.username}")
        count += 1
        
    print(f"Finished. Redistributed subjects for {count} staff members.")

if __name__ == "__main__":
    redistribute_subjects()
