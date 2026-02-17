from django.core.management.base import BaseCommand
from campus.models import FoodItem

class Command(BaseCommand):
    help = 'Populate the database with cafeteria food items'

    def handle(self, *args, **kwargs):
        # Clear existing food items
        FoodItem.objects.all().delete()
        
        food_items = [
            # Breakfast Items
            {'name': 'Idli Sambar', 'description': 'Soft steamed rice cakes served with sambar and chutney', 'price': 40, 'category': 'breakfast'},
            {'name': 'Masala Dosa', 'description': 'Crispy dosa filled with spiced potato masala', 'price': 50, 'category': 'breakfast'},
            {'name': 'Poha', 'description': 'Flattened rice with peanuts, curry leaves and spices', 'price': 30, 'category': 'breakfast'},
            {'name': 'Upma', 'description': 'Savory semolina porridge with vegetables', 'price': 35, 'category': 'breakfast'},
            {'name': 'Vada Sambar', 'description': 'Crispy lentil fritters with sambar', 'price': 45, 'category': 'breakfast'},
            {'name': 'Aloo Paratha', 'description': 'Stuffed flatbread with spiced potato filling', 'price': 50, 'category': 'breakfast'},
            {'name': 'Bread Omelette', 'description': 'Fluffy omelette served with bread slices', 'price': 40, 'category': 'breakfast'},
            {'name': 'Puri Bhaji', 'description': 'Deep fried bread with potato curry', 'price': 45, 'category': 'breakfast'},
            
            # Lunch Items
            {'name': 'Veg Thali', 'description': 'Complete meal with rice, dal, sabzi, roti, and curd', 'price': 80, 'category': 'lunch'},
            {'name': 'Paneer Butter Masala', 'description': 'Cottage cheese in rich tomato gravy with rice/roti', 'price': 90, 'category': 'lunch'},
            {'name': 'Dal Tadka Rice', 'description': 'Tempered lentils served with steamed rice', 'price': 60, 'category': 'lunch'},
            {'name': 'Chole Bhature', 'description': 'Spicy chickpea curry with fried bread', 'price': 70, 'category': 'lunch'},
            {'name': 'Rajma Chawal', 'description': 'Kidney beans curry with rice', 'price': 65, 'category': 'lunch'},
            {'name': 'Veg Biryani', 'description': 'Aromatic rice with mixed vegetables and spices', 'price': 85, 'category': 'lunch'},
            {'name': 'Palak Paneer', 'description': 'Cottage cheese in spinach gravy with rice/roti', 'price': 85, 'category': 'lunch'},
            {'name': 'Mix Veg Curry', 'description': 'Assorted vegetables in curry with rice/roti', 'price': 75, 'category': 'lunch'},
            
            # Snacks
            {'name': 'Samosa', 'description': 'Crispy pastry filled with spiced potatoes (2 pcs)', 'price': 30, 'category': 'snacks'},
            {'name': 'Veg Sandwich', 'description': 'Grilled sandwich with vegetables and cheese', 'price': 50, 'category': 'snacks'},
            {'name': 'Pav Bhaji', 'description': 'Spicy mashed vegetables with buttered bread', 'price': 60, 'category': 'snacks'},
            {'name': 'Bread Pakora', 'description': 'Bread slices dipped in gram flour batter and fried (2 pcs)', 'price': 35, 'category': 'snacks'},
            {'name': 'Veg Cutlet', 'description': 'Crispy vegetable patties (2 pcs)', 'price': 40, 'category': 'snacks'},
            {'name': 'Spring Roll', 'description': 'Crispy rolls filled with vegetables (2 pcs)', 'price': 45, 'category': 'snacks'},
            {'name': 'Paneer Tikka', 'description': 'Grilled cottage cheese cubes with spices', 'price': 70, 'category': 'snacks'},
            {'name': 'Pasta', 'description': 'Italian pasta with vegetables in white/red sauce', 'price': 65, 'category': 'snacks'},
            {'name': 'French Fries', 'description': 'Crispy golden potato fries', 'price': 40, 'category': 'snacks'},
            {'name': 'Veg Burger', 'description': 'Veggie patty burger with cheese and sauces', 'price': 55, 'category': 'snacks'},
            
            # Beverages
            {'name': 'Masala Chai', 'description': 'Hot spiced Indian tea', 'price': 30, 'category': 'beverages'},
            {'name': 'Coffee', 'description': 'Hot filter coffee', 'price': 35, 'category': 'beverages'},
            {'name': 'Cold Coffee', 'description': 'Chilled coffee with ice cream', 'price': 60, 'category': 'beverages'},
            {'name': 'Lassi', 'description': 'Sweet yogurt-based drink', 'price': 40, 'category': 'beverages'},
            {'name': 'Mango Shake', 'description': 'Fresh mango milkshake', 'price': 55, 'category': 'beverages'},
            {'name': 'Chocolate Shake', 'description': 'Rich chocolate milkshake', 'price': 60, 'category': 'beverages'},
            {'name': 'Fresh Lime Soda', 'description': 'Refreshing lime soda with mint', 'price': 35, 'category': 'beverages'},
            {'name': 'Buttermilk', 'description': 'Spiced yogurt drink', 'price': 30, 'category': 'beverages'},
            {'name': 'Orange Juice', 'description': 'Fresh orange juice', 'price': 50, 'category': 'beverages'},
            {'name': 'Mineral Water', 'description': 'Packaged drinking water (1L)', 'price': 30, 'category': 'beverages'},
        ]
        
        created_count = 0
        for item_data in food_items:
            FoodItem.objects.create(**item_data)
            created_count += 1
            
        self.stdout.write(self.style.SUCCESS(f'Successfully created {created_count} food items!'))
