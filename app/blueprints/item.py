from flask import Flask, abort, session, make_response, Blueprint, Response, jsonify, current_app, request, render_template, redirect, url_for, flash
from flask_jwt_extended import jwt_required
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
from models import User, Image, ImageFileInformation, ImageItemAssociation, ImageSEOAccessibility, ImageStorageOptimization, ImageAnalyticsManagement, ImageLegalCompliance, ImageProperties, ImageStatus, StorageLocation, ImageType
from models.items import Item, delete_item_from_db, create_item_from_form, view_item_from_storage
from models.categories import Category
from models.subcategories import Subcategory
from forms import CreateItemForm, CreateItemForm, EditItemForm, ImageUploadForm, MultiImageUploadForm
from utils import handle_response, verify_admin_logged_in_and_active, get_authenticated_user, roles_required, create_object_storage_client, generate_csrf_token, process_mfa_request
from flask_wtf.csrf import CSRFProtect
from PIL import Image as PILImage
import os
import re
from enum import Enum
from io import BytesIO
from proj_routes import relativepath_templates_childviewsformscreateitemhtml, relativepath_templates_childviewsformsedititemhtml, relativepath_templates_childviewsformsuploadimageshtml, relativepath_templates_childviewsadminlistitemshtml, relativepath_templates_childviewsadminviewitemhtml, relativepath_templates_childviewsformsdeletenewedititemhtml


blp = Blueprint('item', __name__)
  
    
@blp.route('/test-image-bucket-connection', methods=['GET'])
def test_connection():

    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    try:
        object_storage_client = create_object_storage_client()
        
        # Use the namespace and bucket name from the config
        namespace = current_app.config['NAMESPACE']
        bucket_name = current_app.config['BUCKET_NAME']
        # List objects in the bucket
        response = object_storage_client.list_objects(namespace, bucket_name)
        
        # Check if objects are returned
        if response.data.objects:
            return jsonify({
                "message": "Connection successful!",
                "objects": [obj.name for obj in response.data.objects]
            })
        else:
            return jsonify({
                "message": "Connection successful, but no objects found in the bucket."
            })
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500
    
# #### Create Item UNSECURED
@blp.route('/create-item', methods=['GET', 'POST'])
def create_item():
    
    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    form = CreateItemForm()

    # Populate category choices
    form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]

    # Initially set subcategory choices to empty
    form.subcategory_id.choices = []

    # If category is selected, populate subcategories dynamically
    if form.category_id.data:
        subcategories = Subcategory.query.filter_by(category_id=form.category_id.data).all()
        form.subcategory_id.choices = [(s.id, s.name) for s in subcategories]
    
    # Check if the form is submitted and valid
    if request.method == 'POST':
        user = get_authenticated_user()  # Call your imported function
        if not user:
            return redirect(url_for('user.login'))  # Redirect if token is invalid/missing

        if form.validate_on_submit():

            # Log the filenames of the uploaded images
            for i in range(1, 5):  # Loop through image fields (1 to 4)
                image_field = getattr(form, f'image{i}')
                
                if image_field.data:
                    # Log the filename of the uploaded image
                    image_filename = secure_filename(image_field.data.filename)
                    
                    # Log image field data type for debugging
                    current_app.logger.info(f"Image {i} data type: {type(image_field.data)}")
                    current_app.logger.info(f"Image {i} uploaded: {image_filename}")

            success, message = create_item_from_form(form)
            if success:
                return redirect(url_for('item.list_items'))
            else:
                current_app.logger.info(f"Form validation failed: {message}")
        else:
            # Debug: Output validation errors if form is not valid
            current_app.logger.info(f"Form validation failed: {form.errors}")
    
    return render_template(relativepath_templates_childviewsformscreateitemhtml, form=form)

#### WORKING Unsecured
@blp.route('/edit-item/<int:id>', methods=['GET', 'POST'])
def edit_item(id):

    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    item = Item.find_by_id(id)
    if item is None:
        # Handle case where item is not found
        flash("Item not found.", "warning")
        return redirect(url_for('item.edit_item')) 

    image_form = ImageUploadForm()
    
    edit_form = EditItemForm(obj=item)
    edit_form.populate_from_item(item)
    edit_form.category_id.choices = [(category.id, category.name) for category in Category.query.all()]
    edit_form.subcategory_id.choices = [(subcategory.id, subcategory.name) for subcategory in Subcategory.query.all()]
    
    template_context = {
        'edit_form': edit_form,
        'image_form': image_form,
        'item': item,
        'csrf_token': generate_csrf_token()
    }

    if request.method == 'POST':
        user = get_authenticated_user()  #Use JWT in cookies to authenticate
        if not user:
            session['return_url'] = request.url  # Save the current URL
            session['template_context'] = {
                'edit_form_data': {field.name: field.data for field in edit_form},
                'image_form_data': {field.name: field.data for field in image_form} if image_form else None,
                'item_id': item.id if item else None,  # Store item ID instead of the whole object
                'csrf_token': generate_csrf_token()
            }
            return handle_response(
                success=False,
                message='Authentication required. Please log in.',
                category='error',
                redirect_url=url_for('user.login'),
                template_name=relativepath_templates_childviewsformsedititemhtml,
                template_context=template_context
            )
        
        else:
        # Check if the form submission is for the 'submit_edit_form'
            if 'submit_edit_form' in request.form:
                if edit_form.validate_on_submit():  # Ensure form is valid
                    try:
                        # Extract data from the form
                        item_name = request.form.get('item_name')
                        description = request.form.get('description')
                        price = request.form.get('price')
                        quantity_in_stock = request.form.get('quantity_in_stock')
                        category_id = request.form.get('category_id')
                        subcategory_id = request.form.get('subcategory_id')

                        # Make sure `item` is correctly retrieved beforehand
                        item.update(
                            item_name=item_name,
                            description=description,
                            price=price,
                            quantity_in_stock=quantity_in_stock,
                            category_id=category_id,
                            subcategory_id=subcategory_id
                        )

                        current_app.logger.info(f"Item {item.id} updated successfully")
                        return handle_response(
                            success=True,
                            message='Item updated successfully!',
                            category='success',
                            redirect_url=url_for('item.edit_item', id=item.id),
                            template_name=relativepath_templates_childviewsformsedititemhtml,
                            template_context=template_context
                        )
                    
                    except Exception as e:
                        # Log the error if any issue occurs during item update
                        current_app.logger.error(f"Error during item update for item {item.id}: {str(e)}")
                        return handle_response(
                            success=False,
                            message=f'Error updating item: {str(e)}',
                            category='danger',
                            template_name=relativepath_templates_childviewsformsedititemhtml,
                            template_context=template_context,
                            status_code=500
                        )

                else:
                    return handle_response(
                        success=False,
                        message='Please correct the errors in the form.',
                        category='error',
                        template_name=relativepath_templates_childviewsformsedititemhtml,
                        template_context=template_context,
                        errors={field.name: field.errors for field in edit_form if field.errors}
                    )
            # Handle image upload form submission (traditional POST, not AJAX in this case)
            if 'submit_image_form' in request.form:
                if image_form.validate_on_submit():
                    try:
                        # Retrieve category and subcategory names by ID from form data
                        category = Category.query.get(item.category_id)
                        subcategory = Subcategory.query.get(item.subcategory_id)

                        if not category or not subcategory:
                            return handle_response(
                                success=False,
                                message='Invalid category or subcategory selection.',
                                category='error',
                                redirect_url=url_for('item.edit_item', id=item.id),
                                template_name=relativepath_templates_childviewsformsedititemhtml,
                                template_context=template_context
                            )
                        
                        uploaded_images = []
                        for i in range(1, 5):  # Loop through image1 to image5
                            image_field = getattr(image_form, f'image{i}')

                            if image_field.data:
                                image_filename = image_field.data.filename
                                current_app.logger.debug(f"Uploading file: {image_filename}")

                                object_key = Item.build_object_key(image_filename, category.name, subcategory.name)

                                file_stream = BytesIO(image_field.data.read()) if not hasattr(image_field.data.stream, 'read') else image_field.data.stream

                                # Upload to Object Storage
                                namespace = current_app.config['NAMESPACE']
                                bucket_name = current_app.config['BUCKET_NAME']
                                region = current_app.config['TENANCYHOMEREGION']
                                object_storage_client = create_object_storage_client()

                                object_storage_client.put_object(
                                    namespace_name=namespace,
                                    bucket_name=bucket_name,
                                    object_name=object_key,
                                    put_object_body=file_stream
                                )

                                image_url = f"https://objectstorage.{region}.oraclecloud.com/n/{namespace}/b/{bucket_name}/o/{object_key}"
                                metadata = {"url": image_url}
                                uploaded_images.append(metadata)

                        # Add images to the item
                        success, message = item.add_images(item.id, uploaded_images, item.category_id, item.subcategory_id)
                        return handle_response(
                            success=success,
                            message=message,
                            category='success' if success else 'error',
                            redirect_url=url_for('item.edit_item', id=item.id) if success else url_for('item.list_items', id=item.id),
                            template_name=relativepath_templates_childviewsformsedititemhtml,
                            template_context=template_context
                        )
                    except Exception as e:
                        current_app.logger.error(f"Error uploading images for item {id}: {e}")
                        flash('An error occurred while uploading the images.', 'error')
                        return handle_response(
                            success=False,
                            message='An error occurred while uploading the images.',
                            category='error',
                            template_name=relativepath_templates_childviewsformsedititemhtml,
                            template_context=template_context,
                            status_code=500
                        )
                else:
                    errors = {field: errors for field, errors in image_form.errors.items()}
                    current_app.logger.error("Form validation failed for submit_image_form.")
                    return handle_response(
                        success=False,
                        message='Image upload validation failed',
                        category='error',
                        errors=errors,
                        template_name=relativepath_templates_childviewsformsedititemhtml,
                        template_context=template_context
                    )
            # Fallback for unknown form submission
            current_app.logger.error("Unknown form submission detected.")
            return handle_response(
                success=False,
                message='Invalid form submission',
                category='error',
                template_name=relativepath_templates_childviewsformsedititemhtml,
                template_context=template_context
            )
            
    if request.method == 'GET':
        # Generate CSRF token
        csrf_token = generate_csrf_token()
        
        # Render the template with the form and CSRF token
        response = make_response(
        render_template(relativepath_templates_childviewsformsedititemhtml, **template_context))
        
        # Set CSRF token in a cookie
        response.set_cookie(
            'csrf_token',
            template_context['csrf_token'],
            secure=False,
            httponly=False,
            samesite='Lax'
        )
        return response

@blp.route('/upload-images/<int:id>', methods=['GET', 'POST'])
def upload_images(id):
    # Retrieve the item using the provided id
    item = Item.query.get_or_404(id)

    # Create the form for uploading images
    image_form = ImageUploadForm()

    # Handle form submission (POST request)
    if request.method == 'POST':
        if image_form.validate_on_submit():
            try:
                # Collect the uploaded images from the form
                uploaded_images = []
                for i in range(1, 5):  # Loop through image1 to image4
                    image_field = getattr(image_form, f'image{i}')
                    if image_field.data:
                        # Check if we are dealing with a FileStorage object
                        if isinstance(image_field.data, FileStorage):
                            uploaded_images.append(image_field.data)
                        else:
                            current_app.logger.error(f"Expected a FileStorage object, got {type(image_field.data)}")
                            flash("Invalid file upload.", 'error')
                            return redirect(url_for('item.upload_images', id=id))

                # Call the class method to handle adding images
                success, message = Item.add_images(item.id, uploaded_images, item.category_id, item.subcategory_id)

                # Flash the appropriate message
                flash(message, 'success' if success else 'error')

                # If success, redirect to the item's edit page
                if success:
                    return redirect(url_for('item.edit_item', id=item.id))
                else:
                    return redirect(url_for('item.upload_images', id=item.id))

            except Exception as e:
                current_app.logger.error(f"Error uploading images for item {id}: {e}")
                flash('An error occurred while uploading the images.', 'error')

    # Render the image upload form (for GET requests)
    return render_template(relativepath_templates_childviewsformsuploadimageshtml, image_form=image_form, item=item)

@blp.route('/list-items', methods=['GET'])
def list_items():
    
    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    user_email = current_user

    # Get user's first name to personalize dashboard
    user_name = User.get_user_first_name_with_email(user_email)

    try:
        
        # Call the method to get items with category and subcategory names
        items = Item.get_items_with_category_and_subcategory()

        if items is None:
            flash("Error fetching items.", "error")
            return redirect(url_for('item.list_items'))

        # Fetch image details for each item
        for item, category_name, subcategory_name in items:
            # Fetch image details based on the item ID
            
            # Call the class method to fetch the image URLs
            image_urls, error = Item.fetch_image_urls(item.id)

            if error:
                flash(f"Error fetching images for item {item.id}: {error}", 'error')
                item.image_urls = []  # In case of error, ensure item has an empty image list
            else:
                item.image_urls = image_urls  # Attach image details to the item

        # Render the list of items along with category, subcategory names, and images
        return render_template(relativepath_templates_childviewsadminlistitemshtml, items=items, user_name=user_name)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@blp.route('/view-item/<int:id>')
def view_item(id):

    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    # Call the class method to fetch the image URLs
    image_urls, error = Item.fetch_image_urls(id)

    if error:
        flash(f"Error: {error}", 'error')
        return redirect(url_for('item.list_items'))
    
    # You can now pass the `image_details` to the template for rendering
    return render_template(relativepath_templates_childviewsadminviewitemhtml, image_details=image_urls)

@blp.route('/delete-item/<int:id>', methods=['GET', 'POST'])
def delete_item(id):
    try:
        # Call the function to delete the item
        delete_item_from_db(id)
        # Flash a success message
        current_app.logger.info(f'Item deleted successfully!')
    except Exception as e:
        # Handle any errors that occur during the deletion
        flash(f"Error deleting item: {str(e)}", 'danger')
    
    # Redirect the user back to the item list page
    return redirect(url_for('item.list_items'))

@blp.route('/view-item-image/<int:id>')
def view_item_image(id):

    # Retrieve the actual image data from cloud storage
    image_data, error = Item.fetch_image_urls(id)

    if error:
        flash(f"Error: {error}", 'error')
        return redirect(url_for('item.list_items'))
    
    # Serve the image as a response
    return Response(image_data, mimetype='image/jpeg')  # Adjust mimetype as necessary (png, jpg, etc.)	

@blp.route('/get-item-image-urls/<int:id>', methods=['GET'])
@jwt_required()
@roles_required(["admin"])
def get_items_image_urls(id):
    item = Item.find_by_id(id)
    
    # Ensure the item exists
    if not item:
        return jsonify({"error": "Item not found"}), 404

    # Get the list of image URLs directly
    image_urls = item.image_urls
    
    # Return the list of URLs directly
    return jsonify(image_urls), 200

@blp.route('/get-image-url-to-delete', methods=['GET'])
@jwt_required()
@roles_required(["admin"])
def get_item_image_url_to_delete(id):
    # Fetch the item from the database using the ID
    data = request.get_json()
    
    # Extract the item's id from the payload
    item_id = data.get('item_id')
    
    # Extract the object's link from the payload
    object_url = data.get('object_link')

    item = Item.find_by_id(item_id)
    if not item:
        return jsonify({"error": "Item not found"}), 404
    
    current_app.logger.info(f"Item with url to delete: {item}")

    # Assuming the 'image_urls' field is a list of dictionaries containing URLs
    image_urls = item.image_urls
    
    current_app.logger.info(f"Image urls: {image_urls}")

    if not image_urls:
        return jsonify({"error": "No image URLs found for this item"}), 404

    matching_url = None

    for item in image_urls:
        if "url" in item:
            # Check if the URL matches the pattern
            if object_url in item["url"]:
                matching_url = item["url"]
                
                current_app.logger.info(f"Matching url: {matching_url}")

                break  # Stop once we find the first match
        elif item is not None:
            raise ValueError("Error: The item does not contain 'url'. Check get_urls_from_item.")
    
    # If a matching URL was found, return it; otherwise, return an error message
    if matching_url:
        return jsonify({"url": matching_url}), 200
    else:
        return jsonify({"error": f"No URL matching the pattern {target_pattern} found."}), 404

@blp.route('/delete-image-url', methods=['POST'])
@jwt_required()
@roles_required(["admin"])
def delete_item_image_url_in_db(url):
    data = request.get_json()
    # Check if data is received correctly
    if not data:
        return jsonify({'message': 'No data provided'}), 400

@blp.route('/delete-image-from-storage', methods=['POST'])
def delete_image_from_storage():
    data = request.get_json()

    if not data:
        return jsonify({'message': 'No data provided'}), 400

    item_id = data.get('item_id')
    object_url = data.get('object_link')

    current_app.logger.info(f"The image url is {object_url}")

    item = Item.query.get_or_404(item_id)

    match = re.search(r'/o/(.+)', object_url)
    if not match:
        return jsonify({"error": "Invalid object link format"}), 400

    object_name = match.group(1)
    current_app.logger.info(f"Object name: {object_name}")

    success, error = Item.remove_url_from_image_list(item_id, object_url)
    if not success:
        return jsonify({"error": error}), 400

    try:
        object_storage_client = create_object_storage_client()
        namespace = current_app.config['NAMESPACE']
        bucket_name = current_app.config['BUCKET_NAME']
        object_storage_client.delete_object(namespace, bucket_name, object_name)

        return jsonify({"status": "success", "message": "Image deleted successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@blp.route("/upload_multi_images_test/<int:id>", methods=['GET', 'POST'])
def upload_multi_images_test(id):

    from extensions import db
    from forms import ItemDetailForm
    from utils import process_uploaded_files
    from models import process_item_update

    item = Item.find_by_id(id)
    current_app.logger.info(f'item.id is {item.id}')
    current_app.logger.info(f'item.id type {type(item.id)}')

    if item is None:
        # If the item is not found, return a 404 error
        abort(404)

    # Initial pre-population with the item found in the database
    item_detail_form = ItemDetailForm(obj=item)
    item_detail_form.category_id.choices = [(category.id, category.name) for category in Category.query.all()]
    item_detail_form.subcategory_id.choices = [(subcategory.id, subcategory.name) for subcategory in Subcategory.query.all()]
    
    if request.method == 'POST':
        try:
            item_name = item_detail_form.item_name.data
            description = item_detail_form.description.data
            price = item_detail_form.price.data
            quantity_in_stock = item_detail_form.quantity_in_stock.data
            category_id = item_detail_form.category_id.data
            subcategory_id = item_detail_form.subcategory_id.data
            image1 = item_detail_form.image1.data
            image2 = item_detail_form.image2.data
            image3 = item_detail_form.image3.data
            image4 = item_detail_form.image4.data

            image_fields_to_process = [
                ('image1', image1),
                ('image2', image2),
                ('image3', image3),
                ('image4', image4)
            ]


            uploaded_files = process_uploaded_files(image_fields_to_process)

            # If it's an error response, return it directly
            if isinstance(uploaded_files, Response):
                return uploaded_files

            # Otherwise, proceed to extract URLs
            try:
                image_urls = [img['image_url'] for img in uploaded_files if 'image_url' in img]
            except Exception as e:
                current_app.logger.exception("Error extracting image URLs from uploaded files.")
                return handle_response(
                    success=False,
                    message=f"Unexpected error extracting image URLs: {str(e)}",
                    category="error",
                    redirect_url=url_for('item.upload_multi_images_test', item=item),
                    status_code=500
                )
            
            update_successful, message, errors = process_item_update(
                
                item, # Pass the item instance
                item_name=item_name,
                description=description,
                price=price,
                quantity_in_stock=quantity_in_stock,
                image_urls=image_urls,
                category_id=category_id,
                subcategory_id=subcategory_id, 
            )

            if update_successful:
                db.session.commit() # Commit the transaction if everything succeeded
                return handle_response(
                    success=True,
                    message=message, # Use the message from process_item_update
                    category='success',
                    redirect_url=url_for('item.upload_multi_images_test', item=item),
                    status_code=200
                )
            
            else:
                db.session.rollback() # Rollback if process_item_update indicated failure
                return handle_response(
                    success=False,
                    message=message, # Use the error message from process_item_update
                    category='warning',
                    errors=errors, # Pass specific errors if available
                    template_name=relativepath_templates_childviewsformsdeletenewedititemhtml,
                    template_context={'form': item_detail_form, 'item': item},
                    status_code=400
                )

        except Exception as e: # This outer catch is for errors not caught by process_item_update
            db.session.rollback() # Ensure rollback for critical outer errors
            current_app.logger.exception("Critical unhandled error in item update route.")
            return handle_response(
                success=False,
                message="Failed to update item due to an unexpected server error.",
                category='error',
                errors={"server_error": [str(e)]},
                template_name=relativepath_templates_childviewsformsdeletenewedititemhtml,
                template_context={'form': item_detail_form, 'item': item},
                status_code=500
            )

    response = render_template(relativepath_templates_childviewsformsdeletenewedititemhtml, form=item_detail_form, item=item , csrf_token=generate_csrf_token())
    return response

