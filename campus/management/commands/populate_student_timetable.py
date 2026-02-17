from django.core.management.base import BaseCommand
from campus.models import CustomUser, Timetable
from datetime import time


class Command(BaseCommand):
    help = 'Populates student timetables with ECE subjects for all students'

    def handle(self, *args, **kwargs):
        # Get all students
        students = CustomUser.objects.filter(role='student')
        
        if not students.exists():
            self.stdout.write(self.style.WARNING('No students found.'))
            return
        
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
        
        total_created = 0
        students_updated = 0
        
        for student in students:
            # Check if student already has timetable
            existing_count = Timetable.objects.filter(student=student).count()
            
            if existing_count > 0:
                self.stdout.write(
                    self.style.WARNING(
                        f'Skipping {student.get_full_name() or student.username} - already has {existing_count} entries'
                    )
                )
                continue
            
            # Create timetable for this student
            subject_index = 0
            created_count = 0
            
            for day in days:
                for i in range(6):  # 6 classes per day
                    subject_data = subjects_data[subject_index % len(subjects_data)]
                    start_time, end_time = time_slots[i]
                    
                    Timetable.objects.create(
                        student=student,
                        day=day,
                        subject=subject_data['subject'],
                        start_time=start_time,
                        end_time=end_time,
                        room_number=subject_data['room'],
                        faculty_name=subject_data['faculty']
                    )
                    
                    subject_index += 1
                    created_count += 1
            
            total_created += created_count
            students_updated += 1
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'✓ Created {created_count} entries for {student.get_full_name() or student.username}'
                )
            )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\n✅ Successfully created {total_created} timetable entries for {students_updated} students'
            )
        )
