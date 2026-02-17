from .models import StaffTimetable
from datetime import time

def create_default_staff_timetable(staff_user, subject1='Communication Systems', subject2='Antenna Theory', slot_offset=0):
    """
    Creates a standard default timetable for a staff member based on required format.
    College Hours: 9:40 AM - 4:20 PM
    Lunch Break: 12:40 PM - 1:20 PM
    Slots: 9:40-10:40, 10:40-11:40, 11:40-12:40, (Lunch), 1:20-2:20, 2:20-3:20, 3:20-4:20
    """
    # Define all possible 1-hour slots
    all_slots = [
        (time(9, 40), time(10, 40)),
        (time(10, 40), time(11, 40)),
        (time(11, 40), time(12, 40)),
        # Lunch Break (12:40 - 1:20)
        (time(13, 20), time(14, 20)),
        (time(14, 20), time(15, 20)),
        (time(15, 20), time(16, 20)),
    ]
    
    # Each staff member gets 2 different slots per day, rotated by slot_offset
    # This ensures "every lecturer teaches only 1 hour per section" (per slot)
    # and variety across staff.
    
    num_slots = len(all_slots)
    
    schedule = {}
    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']
    
    for i, day in enumerate(days):
        # Pick two unique slots for this day based on offset and day index
        idx1 = (slot_offset + i) % num_slots
        idx2 = (slot_offset + i + 2) % num_slots
        
        t1 = all_slots[idx1]
        t2 = all_slots[idx2]
        
        schedule[day] = [
            {'start': t1[0], 'end': t1[1], 'subject': subject1, 'class_name': f'ECE-{"C" if i%2==0 else "A"}'},
            {'start': t2[0], 'end': t2[1], 'subject': subject2, 'class_name': f'ECE-{"A" if i%2==0 else "C"}'},
        ]
    
    for day, sessions in schedule.items():
        for session in sessions:
            StaffTimetable.objects.get_or_create(
                staff=staff_user,
                day=day,
                start_time=session['start'],
                end_time=session['end'],
                defaults={
                    'subject': session['subject'],
                    'class_name': session['class_name']
                }
            )
