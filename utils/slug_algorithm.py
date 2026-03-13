import re
import uuid

### NOT IN USE ###
def generate_item_slug(category_id, subcategory_id, upload_date):
    """
    Generates a unique slug based on the category ID, subcategory ID, upload date, 
    and a UUID prefix to ensure uniqueness.
    """
    # Clean the item name using regex

    formatted_date = upload_date.strftime('%Y%m%d%H%M%S')
    slug = f"{category_id}-{subcategory_id}-{formatted_date}"
    # Add a unique prefix
    slug = uuid.uuid4().hex[:8] + "-" + slug
    return slug
