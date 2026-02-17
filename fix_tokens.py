from campus.models import FoodOrder

# Get all orders sorted by ID
orders = FoodOrder.objects.all().order_by('id')

# Assign sequential token numbers starting from 1
for index, order in enumerate(orders, start=1):
    order.token_number = index
    order.save()
    print(f'Order #{order.id}: Token #{order.token_number}')

print('\n✅ All token numbers updated successfully!')
