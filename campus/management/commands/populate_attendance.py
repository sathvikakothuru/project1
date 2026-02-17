from django.core.management.base import BaseCommand
from campus.models import CustomUser, Attendance
from datetime import date, timedelta
import random

class Command(BaseCommand):
    help = 'Update attendance records with ECE subjects'

    def handle(self, *args, **kwargs):
        # Get all students
        students = CustomUser.objects.filter(role='student')
        
        if not students.exists():
            self.stdout.write(self.style.WARNING('No students found.'))
            return
        
        # Clear existing attendance data
        Attendance.objects.all().delete()
        
        # ECE subjects
        subjects = [
            'Signals and Systems',
            'Digital Electronics',
            'Electromagnetic Theory',
            'Communication Systems',
            'VLSI Design',
            'Microprocessors',
        ]
        
        # Faculty names
        faculty_names = [
            'Dr. Rajesh Kumar',
            'Prof. Anita Sharma',
            'Dr. Suresh Patel',
            'Prof. Meena Iyer',
            'Dr. Vikram Singh',
            'Prof. Priya Reddy',
        ]
        
        # Generate attendance for last 30 days
        count = 0
        today = date.today()
        
        for student in students:
            for i in range(30):
                attendance_date = today - timedelta(days=i)
                
                # Skip Sundays
                if attendance_date.weekday() == 6:
                    continue
                
                # 6 subjects per day (fixed for period-based display)
                for idx, subject in enumerate(subjects):
                    # 85% attendance rate
                    status = 'present' if random.random() < 0.85 else 'absent'
                    faculty = faculty_names[idx % len(faculty_names)]
                    
                    try:
                        Attendance.objects.create(
                            student=student,
                            subject=subject,
                            date=attendance_date,
                            status=status,
                            faculty_name=faculty
                        )
                        count += 1
                    except:
                        pass
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created {count} ECE attendance records for {students.count()} students'))
