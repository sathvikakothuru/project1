from django.core.management.base import BaseCommand
from campus.models import CustomUser, Mark, Timetable
from datetime import datetime
import random


class Command(BaseCommand):
    help = 'Generate random marks for all students based on their timetable subjects'

    def handle(self, *args, **kwargs):
        # Get all students
        students = CustomUser.objects.filter(role='student')
        
        if not students.exists():
            self.stdout.write(self.style.WARNING('No students found.'))
            return
        
        # Clear existing marks
        Mark.objects.all().delete()
        self.stdout.write('Cleared existing marks records.')
        
        entries_created = 0
        exam_types = ['internal', 'midterm', 'final']
        
        for student in students:
            # Get unique subjects from student's timetable
            timetable_entries = Timetable.objects.filter(student=student)
            subjects_with_faculty = timetable_entries.values('subject', 'faculty_name').distinct()
            
            if not subjects_with_faculty:
                self.stdout.write(self.style.WARNING(f'No subjects found for {student.username}'))
                continue
            
            for entry in subjects_with_faculty:
                subject = entry['subject']
                faculty_name = entry['faculty_name']
                
                # Create marks for each exam type
                for exam_type in exam_types:
                    # Generate random marks scaled to 40 (mostly 24-40)
                    rand = random.random()
                    if rand < 0.70:
                        # Good marks (30-38)
                        marks_obtained = random.randint(30, 38)
                    elif rand < 0.90:
                        # Average marks (24-29)
                        marks_obtained = random.randint(24, 29)
                    else:
                        # Excellent marks (38-40)
                        marks_obtained = random.randint(38, 40)
                    
                    Mark.objects.create(
                        student=student,
                        subject=subject,
                        exam_type=exam_type,
                        marks_obtained=marks_obtained,
                        max_marks=40,
                        date=datetime.now().date(),
                        faculty_name=faculty_name
                    )
                    entries_created += 1
        
        self.stdout.write(
            self.style.SUCCESS(
                f'✅ Successfully created {entries_created} marks records!'
            )
        )
        self.stdout.write(
            self.style.SUCCESS(
                f'📊 Generated marks for {students.count()} students across their subjects.'
            )
        )
