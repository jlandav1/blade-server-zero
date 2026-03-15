from flask import Blueprint, Response, render_template, jsonify, request, redirect, url_for, flash, current_app
from extensions import db
from models.categories import Category, create_category
from models.subcategories import Subcategory
from forms import CreateCategoryForm, CreateSubcategoryForm, UpdateCategoryForm
from flask_jwt_extended import jwt_required
from utils import roles_required, verify_admin_logged_in_and_active
from proj_routes import relativepath_templates_childviewsformscategorieshtml, relativepath_templates_childviewsformsupdatecategoryformhtml, relativepath_templates_childviewsformsupdatecategoryformhtml

# Create a blueprint for category management
blp = Blueprint('category', __name__)


@blp.route('/list', methods=['GET'])
def get_all_categories_with_name_description_subcategories():

    categories = Category.find_all_categories()  # Fetch all categories
    return jsonify([
        {
            "id": category.id,
            "name": category.name,
            "description": category.description,
            "subcategories": [
                {
                    "id": subcategory.id,
                    "name": subcategory.name,
                    "description": subcategory.description
                } for subcategory in Subcategory.find_by_category(category.id)  # Fetch subcategories for each category
            ]
        } for category in categories
    ])

@blp.route('/<int:category_id>', methods=['GET'])
def get_category_description_id_name_by_id(category_id):
    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    category = Category.find_by_id(category_id)  # Use the class method
    if category:
        return jsonify({"id": category.id, "name": category.name, "description": category.description})
    return jsonify({"error": "Category not found"}), 404

@blp.route('/get-categories', methods=['GET'])
def get_all_categories_id_and_name():

    try:
        categories = Category.query.all()
        return jsonify({'categories': [{'id': c.id, 'name': c.name} for c in categories]}), 200
    except Exception as e:
        current_app.logger.error(f"Error fetching categories: {e}")
        return jsonify({'error': 'Failed to fetch categories'}), 500

@blp.route('/create-category', methods=['GET', 'POST'])
def create_category():
    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error


    form = CreateCategoryForm()

    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    # Fetch all categories and their associated subcategories
    categories = Category.query.all()  # Get all categories
    category_data = []

    for category in categories:
        subcategories = Subcategory.query.filter_by(category_id=category.id).all()  # Get subcategories for each category
        subcategory_list = [{"id": subcategory.id, "name": subcategory.name} for subcategory in subcategories]
        category_data.append({
            "category": category,
            "subcategories": subcategory_list
        })

    if request.method == 'POST':
        if form.validate_on_submit():
            # Create a new category
            new_category = Category(
                name=form.category_name.data,
                description=form.category_description.data
            )
            db.session.add(new_category)
            db.session.commit()
            flash('Category added successfully!', 'success')
            return redirect(url_for('category.create_category'))

    # Pass the categories and their subcategories to the template
    return render_template(
        relativepath_templates_childviewsformscategorieshtml,
        form=form,
        category_data=category_data  # Now passing both categories and their subcategories
    )

@blp.route('/update/<int:category_id>', methods=['GET', 'POST'])
def update_category(category_id):
    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error

    category = Category.find_by_id(category_id)  # Use the class method
    if not category:
        return jsonify({"error": "Category not found"}), 404
    
    form = UpdateCategoryForm()  # Initialize the form

    if request.method == 'GET':
         # Populate the form with the current subcategory data
        form.category_name.data = category.name
        form.category_description.data = category.description

        # Pass the form to the template for rendering
        return render_template(relativepath_templates_childviewsformsupdatecategoryformhtml, form=form, category=category)
    
    if request.method == 'POST':
        # Handle the form submission and update logic
        if form.validate_on_submit():
            # Update subcategory with form data
            category.name = form.category_name.data
            category.description = form.category_description.data
            db.session.commit()

            # Redirect to a different route after successful update
            return redirect(url_for('category.create_category'))
        
        # If the form is invalid, show error message
        flash("There were errors in the form. Please check your input.")
        return render_template(relativepath_templates_childviewsformsupdatecategoryformhtml, form=form, category=category)
    
@blp.route('/delete/<int:category_id>', methods=['POST'])
def delete_category(category_id):
    
    current_user = verify_admin_logged_in_and_active()
    if isinstance(current_user, Response):  # If the function returned a redirect (user not logged in or inactive)
        return current_user  # Redirect to login or show an error
    
    category = Category.find_by_id(category_id)  # Use the class method to find the category
    if not category:
        flash("Category not found", "danger")  # Show an error message if the category is not found
        return redirect(url_for('category.create_category'))  # Redirect to the category listing page
    
    # Check if the category has subcategories
    if category.subcategories:
        flash("Cannot delete category with linked subcategories. Please delete subcategories first.", "danger")  # Error message
        return redirect(url_for('category.create_category'))  # Redirect back to the category page
    
    try:
        # Delete the category from the database
        category.delete_from_db()

        # Flash a success message
        flash("Category deleted successfully.", "success")

        # Redirect after successful deletion
        return redirect(url_for('category.create_category'))  # Redirect to the category listing or overview page
    except Exception as e:
        # Handle any exception and show an error message
        flash(f"Error deleting category: {str(e)}", "danger")
        return redirect(url_for('category.create_category'))  # Redirect back in case of an error
