from django.core.management.base import BaseCommand
from campus.models import Club

class Command(BaseCommand):
    help = 'Populate the database with various campus clubs'

    def handle(self, *args, **kwargs):
        # Clear existing clubs
        Club.objects.all().delete()
        
        clubs_data = [
            # Technical Clubs
            {
                'name': 'Coding Club',
                'description': 'Learn programming, participate in hackathons, and build amazing projects. We cover Python, Java, Web Development, and more. Perfect for beginners and advanced coders alike!',
            },
            {
                'name': 'Robotics Club',
                'description': 'Design, build, and program robots. Participate in national robotics competitions and learn about Arduino, Raspberry Pi, and automation technologies.',
            },
            {
                'name': 'AI/ML Club',
                'description': 'Explore Artificial Intelligence and Machine Learning. Work on real-world projects, learn about neural networks, deep learning, and data science.',
            },
            
            # Cultural Clubs
            {
                'name': 'Music Club',
                'description': 'Express yourself through music! Learn instruments, form bands, and perform at college events. All genres welcome - from classical to rock!',
            },
            {
                'name': 'Dance Club',
                'description': 'Learn various dance forms including hip-hop, contemporary, classical, and folk. Perform at college festivals and inter-college competitions.',
            },
            {
                'name': 'Drama Club',
                'description': 'Unleash your theatrical talents! Act in plays, learn scriptwriting, and stage management. Perform at annual college drama festivals.',
            },
            {
                'name': 'Photography Club',
                'description': 'Capture moments and tell stories through your lens. Learn photography techniques, photo editing, and participate in photo walks and exhibitions.',
            },
            
            # Sports Clubs
            {
                'name': 'Cricket Club',
                'description': 'Join our cricket team! Regular practice sessions, inter-college tournaments, and coaching from experienced players. All skill levels welcome.',
            },
            {
                'name': 'Football Club',
                'description': 'Play the beautiful game! Weekly matches, professional coaching, and participate in inter-college football leagues and tournaments.',
            },
            {
                'name': 'Basketball Club',
                'description': 'Shoot hoops and improve your game! Regular practice, friendly matches, and compete in inter-college basketball championships.',
            },
            
            # Academic Clubs
            {
                'name': 'Debate Club',
                'description': 'Sharpen your argumentative skills and public speaking. Participate in debates, Model UN, and inter-college debate competitions.',
            },
            {
                'name': 'Quiz Club',
                'description': 'Test your knowledge across various topics! Regular quiz sessions, participate in inter-college quiz competitions and trivia nights.',
            },
            {
                'name': 'Literature Club',
                'description': 'For book lovers and aspiring writers! Discuss literature, creative writing workshops, poetry readings, and publish college magazine.',
            },
            
            # Social Clubs
            {
                'name': 'Environmental Club',
                'description': 'Make a difference for our planet! Organize tree plantation drives, awareness campaigns, and sustainability initiatives on campus.',
            },
            {
                'name': 'Social Service Club',
                'description': 'Give back to society through community service. Organize blood donation camps, teach underprivileged children, and volunteer activities.',
            },
            {
                'name': 'Entrepreneurship Club',
                'description': 'Turn your ideas into reality! Learn about startups, business planning, meet entrepreneurs, and participate in business plan competitions.',
            },
        ]
        
        created_count = 0
        for club_data in clubs_data:
            Club.objects.create(**club_data)
            created_count += 1
            
        self.stdout.write(self.style.SUCCESS(f'Successfully created {created_count} clubs!'))
