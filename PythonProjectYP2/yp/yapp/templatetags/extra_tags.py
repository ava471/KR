from django import template

register = template.Library()

@register.filter(name='get_field_value')
def get_field_value(obj, field_name):
    """Получает значение поля объекта по имени поля"""
    try:
        return getattr(obj, field_name)
    except:
        return ''