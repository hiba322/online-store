from collections import Counter
from decimal import Decimal

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import Product


def product_list(request):
    products = Product.objects.all().order_by('name')
    return render(request, 'shop/product_list.html', {'products': products})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, 'shop/product_detail.html', {'product': product})


def cart_add(request, pk):
    product = get_object_or_404(Product, pk=pk)
    cart = request.session.get('cart', [])
    if not isinstance(cart, list):
        cart = []
    cart.append(pk)
    request.session['cart'] = cart
    request.session.modified = True

    message_text = f'Added {product.name} to your cart.'
    messages.success(request, message_text)

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'message': message_text})

    return redirect('cart_detail')


def cart_remove(request, pk):
    cart = request.session.get('cart', [])
    if not isinstance(cart, list):
        cart = []

    if pk in cart:
        cart.remove(pk)
        request.session['cart'] = cart
        request.session.modified = True

    return redirect('cart_detail')


def cart_detail(request):
    cart_ids = request.session.get('cart', [])
    if not isinstance(cart_ids, list):
        cart_ids = []

    item_counts = Counter(cart_ids)
    products = Product.objects.filter(pk__in=item_counts.keys()).order_by('name')

    cart_items = []
    total = Decimal('0.00')

    for product in products:
        quantity = item_counts.get(product.pk, 0)
        line_total = product.price * quantity
        cart_items.append({
            'product': product,
            'quantity': quantity,
            'line_total': line_total,
        })
        total += line_total

    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total': total,
    })
