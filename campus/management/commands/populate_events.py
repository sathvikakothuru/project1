from django.core.management.base import BaseCommand
from campus.models import Event
from datetime import date, time, timedelta

class Command(BaseCommand):
    help = 'Populate the database with sample campus events'

    def handle(self, *args, **kwargs):
        # Clear existing events
        Event.objects.all().delete()
        
        today = date.today()
        
        events_data = [
            # Events happening today/this week
            {
                'title': 'Python Workshop - Beginner to Advanced',
                'description': 'Learn Python programming from scratch. Topics include variables, functions, OOP, and web development basics. Bring your laptop!',
                'event_date': today,
                'start_time': time(14, 0),
                'end_time': time(17, 0),
                'location': 'Computer Lab 1, Block A',
                'organizer': 'Coding Club',
            },
            {
                'title': 'Annual Sports Day',
                'description': 'Inter-department sports competition featuring cricket, football, basketball, and athletics. All students are encouraged to participate!',
                'event_date': today + timedelta(days=2),
                'start_time': time(9, 0),
                'end_time': time(17, 0),
                'location': 'Main Sports Ground',
                'organizer': 'Sports Committee',
            },
            {
                'title': 'Cultural Fest - Rhythm 2026',
                'description': 'Three-day cultural extravaganza with music, dance, drama, and fashion shows. Special performances by professional artists!',
                'event_date': today + timedelta(days=5),
                'start_time': time(10, 0),
                'end_time': time(20, 0),
                'location': 'Main Auditorium',
                'organizer': 'Cultural Committee',
            },
            
            # Upcoming events (next 2-3 weeks)
            {
                'title': 'Guest Lecture: AI in Healthcare',
                'description': 'Dr. Rajesh Kumar from IIT Delhi will discuss the latest applications of AI and Machine Learning in healthcare and medical diagnosis.',
                'event_date': today + timedelta(days=7),
                'start_time': time(11, 0),
                'end_time': time(13, 0),
                'location': 'Seminar Hall, Block B',
                'organizer': 'AI/ML Club',
            },
            {
                'title': 'Hackathon 2026 - Code for Change',
                'description': '24-hour coding marathon to build innovative solutions for social problems. Prizes worth ₹50,000! Team registration required.',
                'event_date': today + timedelta(days=10),
                'start_time': time(9, 0),
                'end_time': time(9, 0),  # Next day
                'location': 'Innovation Center',
                'organizer': 'Coding Club & Entrepreneurship Club',
            },
            {
                'title': 'Photography Exhibition',
                'description': 'Showcase of stunning photographs captured by our Photography Club members. Theme: "Campus Life Through My Lens"',
                'event_date': today + timedelta(days=12),
                'start_time': time(10, 0),
                'end_time': time(18, 0),
                'location': 'Art Gallery, Main Building',
                'organizer': 'Photography Club',
            },
            {
                'title': 'Career Fair 2026',
                'description': 'Meet recruiters from top companies! 50+ companies participating. Bring multiple copies of your resume. Dress code: Formal.',
                'event_date': today + timedelta(days=14),
                'start_time': time(10, 0),
                'end_time': time(17, 0),
                'location': 'Convention Center',
                'organizer': 'Placement Cell',
            },
            {
                'title': 'Environmental Awareness Campaign',
                'description': 'Tree plantation drive followed by a seminar on sustainable living. Let\'s make our campus greener! All are welcome.',
                'event_date': today + timedelta(days=15),
                'start_time': time(7, 0),
                'end_time': time(12, 0),
                'location': 'Campus Garden',
                'organizer': 'Environmental Club',
            },
            {
                'title': 'Inter-College Debate Competition',
                'description': 'Prestigious debate tournament with participants from 20+ colleges. Topic: "Technology: Boon or Bane for Society"',
                'event_date': today + timedelta(days=18),
                'start_time': time(9, 30),
                'end_time': time(16, 30),
                'location': 'Conference Hall',
                'organizer': 'Debate Club',
            },
            {
                'title': 'Music Night - Live Band Performance',
                'description': 'Enjoy live performances by campus bands and solo artists. Open mic session included. Free entry for all students!',
                'event_date': today + timedelta(days=20),
                'start_time': time(18, 0),
                'end_time': time(21, 0),
                'location': 'Open Air Theatre',
                'organizer': 'Music Club',
            },
            {
                'title': 'Robotics Workshop & Competition',
                'description': 'Learn to build line-following robots and compete for prizes. All components will be provided. No prior experience needed!',
                'event_date': today + timedelta(days=21),
                'start_time': time(10, 0),
                'end_time': time(16, 0),
                'location': 'Robotics Lab, Block C',
                'organizer': 'Robotics Club',
            },
            {
                'title': 'Blood Donation Camp',
                'description': 'Donate blood, save lives! Free health checkup and refreshments for all donors. Organized in collaboration with City Blood Bank.',
                'event_date': today + timedelta(days=25),
                'start_time': time(9, 0),
                'end_time': time(15, 0),
                'location': 'Medical Center',
                'organizer': 'Social Service Club',
            },
        ]
        
        created_count = 0
        for event_data in events_data:
            Event.objects.create(**event_data)
            created_count += 1
            
        self.stdout.write(self.style.SUCCESS(f'Successfully created {created_count} events!'))
