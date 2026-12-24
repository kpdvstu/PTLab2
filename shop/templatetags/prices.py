from django import template

from shop.discounts import apply_discount

register = template.Library()

register.filter('with_discount', apply_discount)
