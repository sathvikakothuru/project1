import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'CampusConnect.settings')
django.setup()

from campus.models import CustomUser, StaffTimetable
from campus.utils import create_default_staff_timetable

def force_populate_all_staff():
    staff_users = CustomUser.objects.filter(role='staff')
    count = 0
    for staff in staff_users:
        # Clear existing entries to ensure they get the "similar" (new) one
        StaffTimetable.objects.filter(staff=staff).delete()
        create_default_staff_timetable(staff)
        print(f"Forced/Updated timetable for: {staff.username}")
        count += 1
    print(f"Finished. Updated {count} staff members.")

if __name__ == "__main__":
    force_populate_all_staff()
