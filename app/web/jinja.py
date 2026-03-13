# app/web/jinja.py
def register_filters(app):
    from utils.currency import currency_filter
    from utils.phone_numbers import phone_format

    filters = {
        "currency": currency_filter,
        "phone_format": phone_format,
    }
    app.jinja_env.filters.update(filters)