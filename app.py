from functools import wraps
import json
import os
from flask import Flask, render_template, redirect, request, session, url_for, flash
from flask_session import Session
from sql import SQL
from werkzeug.security import generate_password_hash

from controllers.user_controller import UserController
from controllers.recipe_controller import RecipeController
from models.user import User

app = Flask(__name__)

app.secret_key = "your-secret-key-here" # IMPORTANT: change this to a random secret key !

# Configure session
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# create the sqlite database if the file does not exist
if not os.path.exists("database.db"):
    open("database.db", "w").close()

    # create the tables
    db = SQL("sqlite:///database.db")
    with open("database.sql", "r") as sql_file:
        [db.execute(sql) for sql in sql_file.read().split(";") if sql.strip()]
        
    # insert an admin user
    admin_user = User("admin", generate_password_hash("adminpassword"), False)
    admin_id = db.execute("INSERT INTO users (username, password_hash, private_account) VALUES (?, ?, ?)", admin_user.login, admin_user.password_hash, admin_user.private_account)
    print(f"Created admin user with ID {admin_id}: {admin_user}")

    default_user = User("lou", generate_password_hash("lou"), True)
    default_id = db.execute("INSERT INTO users (username, password_hash, private_account) VALUES (?, ?, ?)", default_user.login, default_user.password_hash, default_user.private_account)
    print(f"Created admin user with ID {default_id}: {default_user}")

    default_user = User("pierre", generate_password_hash("pierre"), False)
    default_id = db.execute("INSERT INTO users (username, password_hash, private_account) VALUES (?, ?, ?)", default_user.login, default_user.password_hash, default_user.private_account)
    print(f"Created admin user with ID {default_id}: {default_user}")

    default_user = User("mama", generate_password_hash("mama"), True)
    default_id = db.execute("INSERT INTO users (username, password_hash, private_account) VALUES (?, ?, ?)", default_user.login, default_user.password_hash, default_user.private_account)
    print(f"Created admin user with ID {default_id}: {default_user}")

    # insert recipes
    recipes = [
        ("Spaghetti Bolognese", "A classic Italian pasta dish with rich meat sauce.", '["Spaghetti", "ground beef", "tomato sauce", "onions", "garlic", "olive oil", "herbs"]', "1. Cook spaghetti according to package instructions. 2. In a pan, sauté onions and garlic in olive oil. 3. Add ground beef and cook until browned. 4. Pour in tomato sauce and add herbs. Simmer for 20 minutes. 5. Serve sauce over spaghetti.", 3,2),
        ("Margherita Pizza", "Classic Italian pizza with fresh mozzarella and basil.", '["Pizza dough", "tomato sauce", "mozzarella", "basil", "olive oil"]', "1. Preheat oven to 450°F. 2. Roll out pizza dough. 3. Spread tomato sauce. 4. Add mozzarella and basil. 5. Bake for 12-15 minutes until golden.", 2, 2),
        ("Caesar Salad", "Fresh salad with crispy croutons and parmesan cheese.", '["Romaine lettuce", "croutons", "parmesan", "Caesar dressing", "lemon"]', "1. Wash and chop romaine lettuce. 2. Toss with Caesar dressing. 3. Add croutons and parmesan. 4. Serve immediately.", 1, 3),
        ("Chocolate Cake", "Rich and moist chocolate dessert.", '["Flour", "cocoa powder", "eggs", "sugar", "butter", "milk", "vanilla"]', "1. Mix dry ingredients. 2. Combine wet ingredients. 3. Mix together. 4. Pour into greased pan. 5. Bake at 350°F for 30 minutes.", 5, 4),
    ]
    
    for recipe in recipes:
        db.execute(
            "INSERT INTO recipes (title, description, ingredients, instructions, rating, user_id, status) VALUES (?, ?, ?, ?, ?, ?, ?)",
            *recipe,
            "valide"
        )

else:
    db = SQL("sqlite:///database.db")

user_controller = UserController(db)
recipe_controller = RecipeController(db)

def login_required(f):
    """
    Decorator to require login
    Redirects to the login page if the user is not logged in
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = None
        if session.get("user") is None:
            flash("Please login first", "error")
            return redirect(url_for("login"))

        return f(user, *args, **kwargs)

    return decorated_function

def adminlogin_required(f):
    """
    Decorator to require admin login
    Redirects to the login page if the user is not logged in as admin
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = None
        if session.get("user") is None or session["user"]["login"] != "admin":
            flash("Admin access required", "error")
            return redirect(url_for("login"))

        return f(user, *args, **kwargs)

    return decorated_function


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        userName = request.form.get("name")
        userPassword = request.form.get("password")
        user = user_controller.get_by_username(userName)
        if user is None or not user.verify_password(userPassword):
            flash("Utilisateur ou mot de passe incorrect", "error")
            return redirect("/login")
        session["user"] = user.to_session()
        return redirect("/")
    return render_template("accounts/login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        userName = request.form.get("name")
        userPassword = request.form.get("password")
        account_type = request.form.get("account_type")
        if account_type == "private":
            private_account = True
        else:
            private_account = False
        if user_controller.get_by_username(userName) is not None:
            return redirect("/register")
        new_user = User(userName, generate_password_hash(userPassword), private_account)
        user_controller.create_user(new_user)
        return redirect("/")
    return render_template("accounts/register.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/recipes")
@login_required
def recipes_root(user):
    if session["user"]["login"] == 'admin':
        list_recipes = recipe_controller.get_admin()
    else:
        list_recipes = recipe_controller.get_accessible()
    return render_template("recipes/recipes.html", recipes=list_recipes, userlist=False)

@app.route("/recipes/<int:recipe_id>")
@login_required
def recipe_detail(user, recipe_id):
    if session["user"]["login"] == 'admin':
        recipe = recipe_controller.get_by_id_admin(recipe_id)
    else:
        recipe = recipe_controller.get_by_id(recipe_id)
    if recipe is None:
        flash("Recette non trouvée", "error")
        return redirect("/recipes")
    recipe.ingredients = json.loads(recipe.ingredients)
    return render_template("recipes/recipe_detail.html", recipe=recipe)

@app.route("/userProfile")
@login_required
def user_profile(user): 
    list_recipes = recipe_controller.get_by_user_id(session["user"]["id"])
    return render_template("recipes/recipes.html", recipes=list_recipes, userlist=True)

@app.route("/userProfile/<int:recipe_id>")
@login_required
def user_profile_recipe_detail(user, recipe_id):
    recipe = recipe_controller.get_by_id(recipe_id, session["user"]["private_account"], session["user"]["id"])
    if recipe is None:
        flash("Recette non trouvée", "error")
        return redirect("/userProfile")
    recipe.ingredients = json.loads(recipe.ingredients)
    return render_template("recipes/recipe_detail.html", recipe=recipe)


@app.route("/add_recipe", methods=["GET", "POST"])
@login_required
def add_recipe(user):
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        ingredients = request.form.get("ingredients")
        instructions = request.form.get("instructions")
        
        from models.recipe import Recipe
        recipe = Recipe(title, description, ingredients, instructions)
        recipe_controller.create(recipe, session["user"]["id"])
        
        flash("Recette créée avec succès - En attente de validation par un administrateur", "success")
        return redirect("/recipes")
    
    return render_template("recipes/add_recipe.html")

@app.route("/admin/recipes", methods=["GET"])
@login_required
@adminlogin_required
def admin_recipes(user, user2):
    all_recipes = recipe_controller.get_admin()
    return render_template("admin/recipes_validation.html", recipes=all_recipes)

@app.route("/admin/recipe/<int:recipe_id>/delete", methods=["POST"])
@login_required
@adminlogin_required
def delete_recipe(user, user2, recipe_id):
    recipe_controller.delete(recipe_id)
    flash("Recette supprimée avec succès", "success")
    return redirect("/admin/recipes")

@app.route("/admin/userManagement", methods=["GET"])
@login_required
def admin_user_management(user):
    if session["user"]["login"] != "admin":
        flash("Accès refusé", "error")
        return redirect("/")
    
    all_users = user_controller.get_all_users()

    return render_template("admin/user_management.html", users=all_users)


@app.route("/admin/recipe/<int:recipe_id>/status", methods=["POST"])
@login_required
def update_recipe_status(user, recipe_id):
    if session["user"]["login"] != "admin":
        flash("Accès refusé", "error")
        return redirect("/")
    
    status = request.form.get("status")
    notes = request.form.get("notes")
    
    try:
        recipe_controller.update_status(recipe_id, status, notes)
        flash(f"Recette mise à jour avec le statut: {status}", "success")
    except ValueError as e:
        flash(str(e), "error")
    
    return redirect("/admin/recipes")

from flask import request, jsonify, g # Assurez-vous d'importer request et jsonify

@app.route("/update_account_type", methods=["POST"])
@login_required
def update_account_type(user):
    data = request.get_json()

    if data is None or 'account_type' not in data:
        return jsonify({"error": "Données invalides ou manquantes"}), 400
        
    account_type = data.get("account_type")
    is_private = (account_type == "private")

    session["user"]["private_account"] = is_private
    user_controller.update_private_account(session["user"]["id"], is_private)

    return jsonify({"success": True, "private": is_private}), 200
    

@app.route("/admin/user/<int:user_id>/delete", methods=["POST"])
@login_required
@adminlogin_required
def delete_user(user, user2, user_id):
    if session["user"]["login"] != "admin":
        flash("Accès refusé", "error")
        return redirect("/")
    
    user_controller.delete(user_id)
    flash("Utilisateur supprimé avec succès", "success")
    return redirect("/admin/userManagement")


if __name__ == "__main__":
    app.run(debug=True)
