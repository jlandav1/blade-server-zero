CURRENCY_SYMBOLS = {
    "USD": "$",
    "EUR": "€",
}

def currency_filter(value):
    """Format a number as a currency."""
    if value is None:
        return ''
    try:
        return "${:,.2f}".format(value)  # Formats to USD, you can customize for other currencies
    except (ValueError, TypeError):
        return value