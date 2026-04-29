from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from products.models import Product
from .models import Order


def get_user_role(user):
    if not user.is_authenticated:
        return 'guest'
    if user.is_superuser:
        return 'admin'
    if user.groups.filter(name='managers').exists():
        return 'manager'
    return 'client'


def is_manager_or_admin(user):
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name='managers').exists()


@login_required
def order_list(request):
    user_role = get_user_role(request.user)
    
    if user_role in ['admin', 'manager']:
        orders = Order.objects.select_related('user', 'product').all()
    else:
        orders = Order.objects.select_related('product').filter(user=request.user)
    
    return render(request, 'orders/order_list.html', {
        'orders': orders,
        'user_role': user_role,
    })


@login_required
def order_create(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    user_role = get_user_role(request.user)
    
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        
        if quantity > product.quantity:
            messages.error(request, f'Недостаточно товара на складе. Доступно: {product.quantity}')
            return redirect('products:product_list')
        
        Order.objects.create(
            user=request.user,
            product=product,
            quantity=quantity
        )
        messages.success(request, f'Заказ на товар "{product.name}" оформлен!')
        return redirect('orders:order_list')
    
    return render(request, 'orders/order_form.html', {
        'product': product,
        'user_role': user_role,
    })


@user_passes_test(is_manager_or_admin)
def order_update(request, pk):
    order = get_object_or_404(Order, id=pk)
    user_role = get_user_role(request.user)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        order.status = new_status
        order.save()
        messages.success(request, f'Статус заказа #{order.id} изменён')
        return redirect('orders:order_list')
    
    return render(request, 'orders/order_edit.html', {
        'order': order,
        'user_role': user_role,
    })


@user_passes_test(is_manager_or_admin)
def order_delete(request, pk):
    order = get_object_or_404(Order, id=pk)
    user_role = get_user_role(request.user)
    
    if request.method == 'POST':
        order.delete()
        messages.success(request, f'Заказ #{order.id} удалён')
        return redirect('orders:order_list')
    
    return render(request, 'orders/order_confirm_delete.html', {
        'order': order,
        'user_role': user_role,
    })