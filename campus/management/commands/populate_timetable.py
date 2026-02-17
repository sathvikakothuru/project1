from django.core.management.base import BaseCommand
from campus.models import CustomUser, StaffTimetable
from datetime import time


class Command(BaseCommand):
    help = 'Populates staff timetable with sample data for a full week'

    def handle(self, *args, **kwargs):
        # Get all staff users
        staff_users = CustomUser.objects.filter(role='staff')
        
        if not staff_users.exists():
            self.stdout.write(self.style.ERROR('No staff users found. Please create a staff user first.'))
            return
        
        # Sample timetable data for a week
        sample_schedule = [
            # Monday
            {'day': 'monday', 'class_name': 'ECE-A', 'start_time': time(9, 0), 'end_time': time(10, 0), 'subject': 'Digital Electronics'},
            {'day': 'monday', 'class_name': 'ECE-B', 'start_time': time(10, 15), 'end_time': time(11, 15), 'subject': 'Signals and Systems'},
            {'day': 'monday', 'class_name': 'ECE-A', 'start_time': time(11, 30), 'end_time': time(12, 30), 'subject': 'Electromagnetic Theory'},
            {'day': 'monday', 'class_name': 'ECE-C', 'start_time': time(14, 0), 'end_time': time(15, 0), 'subject': 'Communication Systems'},
            
            # Tuesday
            {'day': 'tuesday', 'class_name': 'ECE-B', 'start_time': time(9, 0), 'end_time': time(10, 0), 'subject': 'Digital Electronics'},
            {'day': 'tuesday', 'class_name': 'ECE-A', 'start_time': time(10, 15), 'end_time': time(11, 15), 'subject': 'VLSI Design'},
            {'day': 'tuesday', 'class_name': 'ECE-C', 'start_time': time(11, 30), 'end_time': time(12, 30), 'subject': 'Microprocessors'},
            {'day': 'tuesday', 'class_name': 'ECE-B', 'start_time': time(14, 0), 'end_time': time(15, 0), 'subject': 'Control Systems'},
            
            # Wednesday
            {'day': 'wednesday', 'class_name': 'ECE-A', 'start_time': time(9, 0), 'end_time': time(10, 0), 'subject': 'Embedded Systems'},
            {'day': 'wednesday', 'class_name': 'ECE-C', 'start_time': time(10, 15), 'end_time': time(11, 15), 'subject': 'Digital Electronics'},
            {'day': 'wednesday', 'class_name': 'ECE-B', 'start_time': time(11, 30), 'end_time': time(12, 30), 'subject': 'Signals and Systems'},
            {'day': 'wednesday', 'class_name': 'ECE-A', 'start_time': time(14, 0), 'end_time': time(15, 0), 'subject': 'Communication Systems'},
            
            # Thursday
            {'day': 'thursday', 'class_name': 'ECE-B', 'start_time': time(9, 0), 'end_time': time(10, 0), 'subject': 'VLSI Design'},
            {'day': 'thursday', 'class_name': 'ECE-C', 'start_time': time(10, 15), 'end_time': time(11, 15), 'subject': 'Electromagnetic Theory'},
            {'day': 'thursday', 'class_name': 'ECE-A', 'start_time': time(11, 30), 'end_time': time(12, 30), 'subject': 'Microprocessors'},
            {'day': 'thursday', 'class_name': 'ECE-B', 'start_time': time(14, 0), 'end_time': time(15, 0), 'subject': 'Embedded Systems'},
            
            # Friday
            {'day': 'friday', 'class_name': 'ECE-C', 'start_time': time(9, 0), 'end_time': time(10, 0), 'subject': 'Control Systems'},
            {'day': 'friday', 'class_name': 'ECE-A', 'start_time': time(10, 15), 'end_time': time(11, 15), 'subject': 'Digital Electronics'},
            {'day': 'friday', 'class_name': 'ECE-B', 'start_time': time(11, 30), 'end_time': time(12, 30), 'subject': 'Communication Systems'},
            {'day': 'friday', 'class_name': 'ECE-C', 'start_time': time(14, 0), 'end_time': time(15, 0), 'subject': 'VLSI Design'},
            
            # Saturday
            {'day': 'saturday', 'class_name': 'ECE-A', 'start_time': time(9, 0), 'end_time': time(10, 0), 'subject': 'Control Systems'},
            {'day': 'saturday', 'class_name': 'ECE-B', 'start_time': time(10, 15), 'end_time': time(11, 15), 'subject': 'Electromagnetic Theory'},
            {'day': 'saturday', 'class_name': 'ECE-C', 'start_time': time(11, 30), 'end_time': time(12, 30), 'subject': 'Embedded Systems'},
        ]
        
        # Populate timetable for each staff user
        for staff in staff_users:
            # Clear existing timetable for this staff
            StaffTimetable.objects.filter(staff=staff).delete()
            
            # Create new entries
            created_count = 0
            for entry in sample_schedule:
                StaffTimetable.objects.create(
                    staff=staff,
                    day=entry['day'],
                    class_name=entry['class_name'],
                    start_time=entry['start_time'],
                    end_time=entry['end_time'],
                    subject=entry['subject']
                )
                created_count += 1
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully created {created_count} timetable entries for {staff.get_full_name() or staff.username}'
                )
            )
        
        self.stdout.write(self.style.SUCCESS('\n✅ Timetable population complete!'))
        self.stdout.write(self.style.SUCCESS('You can now view your timetable at: http://127.0.0.1:8000/staff/timetable/'))
