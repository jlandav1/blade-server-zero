from models import Item
from extensions import db
from flask import Response
from models.categories import Category
from utils import verify_admin_logged_in_and_active
from forms import CreateSubcategoryForm, UpdateSubcategoryForm
from flask import Blueprint, render_template, jsonify, request, redirect, url_for, flash
from models.subcategories import Subcategory, create_subcategory, subcategories_in_category
from proj_routes import relativepath_templates_childviewsformssubcategorieshtml, relativepath_templates_childviewsformsupdatesubcategoryformhtml

# Create a blueprint for category management
blp = Blueprint('subcategory', __name__)

@blp.route('/get-curated-subcategories/<int:category_id>', methods=['GET'])
def get_filtered_subcategories(category_id):
    
    # Retrieve the subcategories based on the category_id from the route
    subcategories = subcategories_in_category(category_id)
    # Return the subcategories as a JSON response
    return jsonify({'subcategories': [{'id': s.id, 'name': s.name} for s in subcategories]})

@blp.route('/create-subcategory/<int:category_id>', methods=['GET', 'POST'])
def create_subcategory(category_id):

    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    form = CreateSubcategoryForm()
    category = Category.query.get_or_404(category_id)
    if form.validate_on_submit():
        new_subcategory = Subcategory(
            name=form.subcategory_name.data,
            description=form.subcategory_description.data,
            category_id=category.id
        )
        db.session.add(new_subcategory)
        db.session.commit()
        flash('Subcategory added successfully!', 'success')
        return redirect(url_for('subcategory.create_subcategory', category_id=category_id))

    subcategories = Subcategory.query.filter_by(category_id=category_id).all()
    return render_template(
        relativepath_templates_childviewsformssubcategorieshtml,
        form=form,
        category=category,
        subcategories=subcategories
    )

@blp.route('/update/<int:subcategory_id>', methods=['GET', 'POST'])
def update_subcategory(subcategory_id):

    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    subcategory = Subcategory.find_by_id(subcategory_id)  # Find the subcategory by ID
    subcategory_name=subcategory.name
    category_id = subcategory.category_id
    if not subcategory:
        return jsonify({"error": "Subcategory not found"}), 404

    form = UpdateSubcategoryForm()  # Initialize the form

    if request.method == 'GET':
        # Populate the form with the current subcategory data
        form.subcategory_name.data = subcategory.name
        form.subcategory_description.data = subcategory.description

        # Pass the form to the template for rendering
        return render_template(relativepath_templates_childviewsformsupdatesubcategoryformhtml, form=form, subcategory=subcategory, subcategory_name=subcategory_name, category_id=category_id)

    if request.method == 'POST':
        # Handle the form submission and update logic
        if form.validate_on_submit():
            # Update subcategory with form data
            subcategory.name = form.subcategory_name.data
            subcategory.description = form.subcategory_description.data
            db.session.commit()

            # Redirect to a different route after successful update
            flash('Updated!', 'success')
            return redirect(url_for('subcategory.update_subcategory', subcategory_id=subcategory_id))
        
        # If the form is invalid, show error message
        flash("There were errors in the form. Please check your input.")
        return render_template(relativepath_templates_childviewsformsupdatesubcategoryformhtml, form=form, subcategory=subcategory)
    
@blp.route('/delete/<int:subcategory_id>', methods=['POST'])
def delete_subcategory(subcategory_id):

    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    subcategory = Subcategory.find_by_id(subcategory_id)  # Find the subcategory by ID
    if not subcategory:
        return jsonify({"error": "Subcategory not found"}), 404

    # Check for dependent items directly via query as a fallback
    try:
        dependent_items = Item.query.filter_by(subcategory_id=subcategory_id).first()
        if dependent_items:
            flash("Cannot delete subcategory because there are associated items. Please delete the items first.", "danger")
            return redirect(url_for('category.create_category', category_id=subcategory.category_id))
    except Exception as e:
        flash(f"Error checking for dependent items: {str(e)}", "danger")
        return redirect(url_for('category.create_category', category_id=subcategory.category_id))

    if request.form.get('_method') == 'DELETE':  # Check if the form is simulating a DELETE request
        try:
            # Delete the subcategory without committing immediately
            subcategory.delete_from_db()  # Deletes but doesn't commit
            db.session.commit()  # Commit the transaction here

            # Flash a success message
            flash("Subcategory successfully deleted.", "success")

            # Redirect after successful deletion
            return redirect(url_for('category.create_category', category_id=subcategory.category_id))
        except IntegrityError as integrity_err:
            db.session.rollback()  # Roll back the transaction
            flash("Cannot delete subcategory because there is an item already associated with the subcategory. It must be deleted before the subcategory can be deleted.", "danger")
            return redirect(url_for('category.create_category', category_id=subcategory.category_id))
        except SQLAlchemyError as db_err:
            db.session.rollback()  # Roll back the transaction
            flash(f"Database error occurred: {str(db_err)}", "danger")
            return redirect(url_for('category.create_category', category_id=subcategory.category_id))
        except Exception as e:
            db.session.rollback()  # Roll back the transaction
            flash(f"Unexpected error deleting subcategory: {str(e)}", "danger")
            return redirect(url_for('category.create_category', category_id=subcategory.category_id))
    else:
        return jsonify({"error": "Invalid method"}), 405


@blp.route('/list', methods=['GET'])
def get_subcategories():
 
    subcategories = Subcategory.find_all_subcategories()  # Direct query as before
    return jsonify([{"id": subcategory.id, "name": subcategory.name, "description": subcategory.description} for subcategory in subcategories])    

@blp.route('/get-subcategories/<int:category_id>', methods=['GET'])
def get_subcategories_by_category_id(category_id):
   
    subcategories = Subcategory.query.filter_by(category_id=category_id).all()
    return jsonify([{'id': subcategory.id, 'name': subcategory.name} for subcategory in subcategories])

@blp.route('/list/<int:category_id>', methods=['GET'])
def get_subcategories_by_category(category_id):

    subcategories = Subcategory.find_by_category(category_id)  # Fetch subcategories for the specific category
    return jsonify([{"id": subcategory.id, "name": subcategory.name, "description": subcategory.description} for subcategory in subcategories])

@blp.route('/<int:subcategory_id>', methods=['GET'])
def get_subcategory(subcategory_id):

    subcategory = Subcategory.find_by_id(subcategory_id)  # Use the class method
    if subcategory:
        return jsonify({"id": subcategory.id, "name": subcategory.name, "description": subcategory.description})
    return jsonify({"error": "Subcategory not found"}), 404

