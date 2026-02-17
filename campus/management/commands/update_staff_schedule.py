from django.core.management.base import BaseCommand
from campus.models import CustomUser, StaffTimetable
from datetime import time


class Command(BaseCommand):
    help = 'Update staff timetable with realistic college schedule'

    def handle(self, *args, **kwargs):
        # Clear existing staff timetable entries
        StaffTimetable.objects.all().delete()
        self.stdout.write('Cleared existing staff timetable entries.')
        
        # Get all staff users
        staff_users = CustomUser.objects.filter(role='staff')
        
        if not staff_users.exists():
            self.stdout.write(self.style.WARNING('No staff users found.'))
            return
        
        # College schedule (9:40 AM - 4:20 PM, Lunch: 12:40 PM - 1:20 PM)
        # Time slots: 1 hour each
        time_slots = [
            (time(9, 40), time(10, 40)),   # Period 1
            (time(10, 40), time(11, 40)),  # Period 2
            (time(11, 40), time(12, 40)),  # Period 3
            # Lunch break: 12:40 PM - 1:20 PM
            (time(13, 20), time(14, 20)),  # Period 4
            (time(14, 20), time(15, 20)),  # Period 5
            (time(15, 20), time(16, 20)),  # Period 6
        ]
        
        # ECE subjects (each staff teaches 2 subjects)
        subject_pairs = [
            ['Digital Signal Processing', 'VLSI Design'],
            ['Microprocessors', 'Embedded Systems'],
            ['Communication Systems', 'Antenna Theory'],
            ['Control Systems', 'Power Electronics'],
            ['Digital Electronics', 'Analog Circuits'],
        ]
        
        # Classes
        classes = ['ECE-A', 'ECE-B', 'ECE-C']
        
        # Days
        days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
        
        entries_created = 0
        
        for idx, staff in enumerate(staff_users):
            # Each staff teaches 2 subjects
            subjects = subject_pairs[idx % len(subject_pairs)]
            
            # Assign 2 classes per day with DIFFERENT timings each day
            for day_idx, day in enumerate(days):
                # Vary the time slots based on the day
                # This ensures different timings for each day
                morning_slot_idx = (idx + day_idx) % 3  # Rotate through first 3 slots
                afternoon_slot_idx = (idx + day_idx) % 3  # Rotate through last 3 slots
                
                morning_slot = time_slots[morning_slot_idx]
                afternoon_slot = time_slots[3 + afternoon_slot_idx]
                
                # First subject - morning slot
                StaffTimetable.objects.create(
                    staff=staff,
                    day=day,
                    class_name=classes[idx % len(classes)],
                    start_time=morning_slot[0],
                    end_time=morning_slot[1],
                    subject=subjects[0]
                )
                entries_created += 1
                
                # Second subject - afternoon slot
                StaffTimetable.objects.create(
                    staff=staff,
                    day=day,
                    class_name=classes[(idx + 1) % len(classes)],
                    start_time=afternoon_slot[0],
                    end_time=afternoon_slot[1],
                    subject=subjects[1]
                )
                entries_created += 1
        
        self.stdout.write(
            self.style.SUCCESS(
                f'✅ Successfully created {entries_created} staff timetable entries!'
            )
        )
        self.stdout.write(
            self.style.SUCCESS(
                f'📚 Each staff member teaches 2 subjects across {len(days)} days.'
            )
        )
