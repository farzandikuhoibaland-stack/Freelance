from django import template

register = template.Library()


@register.filter
def stars(rating):
    full = int(rating + 0.5)
    return '⭐' * full + '☆' * (5 - full)
