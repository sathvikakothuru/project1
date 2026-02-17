from django.core.management.base import BaseCommand
from campus.models import CustomUser
from django.db.models import Count


class Command(BaseCommand):
    help = 'Find and remove duplicate user accounts'

    def handle(self, *args, **kwargs):
        # Find duplicate roll numbers
        duplicates = CustomUser.objects.values('roll_number').annotate(
            count=Count('id')
        ).filter(count__gt=1, roll_number__isnull=False)
        
        if not duplicates:
            self.stdout.write(self.style.SUCCESS('No duplicate roll numbers found.'))
            return
        
        self.stdout.write(self.style.WARNING(f'Found {len(duplicates)} duplicate roll numbers:'))
        
        for dup in duplicates:
            roll_number = dup['roll_number']
            users = CustomUser.objects.filter(roll_number=roll_number).order_by('id')
            
            self.stdout.write(f'\nRoll Number: {roll_number} ({dup["count"]} accounts)')
            
            # Keep the first user, delete the rest
            first_user = users.first()
            duplicates_to_delete = users.exclude(id=first_user.id)
            
            for user in duplicates_to_delete:
                self.stdout.write(
                    self.style.WARNING(
                        f'  Deleting: {user.username} (ID: {user.id}, Email: {user.email})'
                    )
                )
                user.delete()
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'  Kept: {first_user.username} (ID: {first_user.id}, Email: {first_user.email})'
                )
            )
        
        self.stdout.write(self.style.SUCCESS('\n✅ Duplicate cleanup complete!'))
