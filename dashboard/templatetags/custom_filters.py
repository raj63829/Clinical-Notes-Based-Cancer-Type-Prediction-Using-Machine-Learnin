from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Get item from dictionary."""
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    elif isinstance(dictionary, list):
        try:
            return dictionary[int(key)]
        except (ValueError, IndexError):
            return None
    return None
