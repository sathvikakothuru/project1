import os
import requests
from django.core.management.base import BaseCommand
from django.core.files import File
from django.core.files.temp import NamedTemporaryFile
from campus.models import FoodItem

class Command(BaseCommand):
    help = 'Download and assign food images to menu items'

    # Free food images from Unsplash (sample URLs - these are placeholder examples)
    FOOD_IMAGES = {
        # Breakfast
        'Idli Sambar': 'https://images.unsplash.com/photo-1630383249896-424e482df921?w=400',
        'Masala Dosa': 'https://images.unsplash.com/photo-1668236543090-82eba5ee5976?w=400',
        'Poha': 'https://images.unsplash.com/photo-1606491956689-2ea866880c84?w=400',
        'Upma': 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400',
        'Vada Sambar': 'https://images.unsplash.com/photo-1626776876729-bab4fe8c5b4e?w=400',
        'Aloo Paratha': 'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400',
        'Bread Omelette': 'https://images.unsplash.com/photo-1608039829572-78524f79c4c7?w=400',
        'Puri Bhaji': 'https://images.unsplash.com/photo-1626074353765-517a65aded1e?w=400',
        
        # Lunch
        'Veg Thali': 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=400',
        'Paneer Butter Masala': 'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400',
        'Dal Tadka Rice': 'https://images.unsplash.com/photo-1546833998-877b37c2e5c6?w=400',
        'Chole Bhature': 'https://images.unsplash.com/photo-1626074353765-517a65aded1e?w=400',
        'Rajma Chawal': 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=400',
        'Veg Biryani': 'https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=400',
        'Palak Paneer': 'https://images.unsplash.com/photo-1645177628172-a94c30a5e6c8?w=400',
        'Mix Veg Curry': 'https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=400',
        
        # Snacks
        'Samosa': 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400',
        'Veg Sandwich': 'https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=400',
        'Pav Bhaji': 'https://images.unsplash.com/photo-1606491956689-2ea866880c84?w=400',
        'Bread Pakora': 'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400',
        'Veg Cutlet': 'https://images.unsplash.com/photo-1625398407796-82650a8c135f?w=400',
        'Spring Roll': 'https://images.unsplash.com/photo-1625398407796-82650a8c135f?w=400',
        'Paneer Tikka': 'https://images.unsplash.com/photo-1599487488170-d11ec9c172f0?w=400',
        'Pasta': 'https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?w=400',
        'French Fries': 'https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=400',
        'Veg Burger': 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?w=400',
        
        # Beverages
        'Masala Chai': 'https://images.unsplash.com/photo-1597318181390-8a9b6d5e6f4e?w=400',
        'Coffee': 'https://images.unsplash.com/photo-1509042239860-f550ce710b93?w=400',
        'Cold Coffee': 'https://images.unsplash.com/photo-1517487881594-2787fef5ebf7?w=400',
        'Lassi': 'https://images.unsplash.com/photo-1623428187969-5da2dcea5ebf?w=400',
        'Mango Shake': 'https://images.unsplash.com/photo-1623428187969-5da2dcea5ebf?w=400',
        'Chocolate Shake': 'https://images.unsplash.com/photo-1572490122747-3968b75cc699?w=400',
        'Fresh Lime Soda': 'https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=400',
        'Buttermilk': 'https://images.unsplash.com/photo-1623428187969-5da2dcea5ebf?w=400',
        'Orange Juice': 'https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=400',
        'Mineral Water': 'https://images.unsplash.com/photo-1548839140-29a749e1cf4d?w=400',
    }

    def handle(self, *args, **kwargs):
        updated_count = 0
        
        for item_name, image_url in self.FOOD_IMAGES.items():
            try:
                food_item = FoodItem.objects.get(name=item_name)
                
                # Skip if already has an image
                if food_item.image:
                    self.stdout.write(f'Skipping {item_name} - already has image')
                    continue
                
                # Download image
                response = requests.get(image_url, timeout=10)
                if response.status_code == 200:
                    img_temp = NamedTemporaryFile(delete=True)
                    img_temp.write(response.content)
                    img_temp.flush()
                    
                    # Save to model
                    filename = f"{item_name.lower().replace(' ', '_')}.jpg"
                    food_item.image.save(filename, File(img_temp), save=True)
                    updated_count += 1
                    self.stdout.write(self.style.SUCCESS(f'✓ Added image for {item_name}'))
                else:
                    self.stdout.write(self.style.WARNING(f'✗ Failed to download image for {item_name}'))
                    
            except FoodItem.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'✗ Food item not found: {item_name}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'✗ Error processing {item_name}: {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS(f'\nSuccessfully added images to {updated_count} food items!'))
