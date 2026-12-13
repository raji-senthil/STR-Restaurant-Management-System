from models import db, Admin, FoodItem, RestaurantTable


MENU_DATA = [
    # Breakfast
    ("Idli", "Breakfast", "Soft steamed rice cakes served with sambar and coconut chutney.", 30, "breakfast.jpg"),
    ("Dosa", "Breakfast", "Crispy golden South Indian rice crepe served with chutney and sambar.", 50, "breakfast.jpg"),
    ("Masala Dosa", "Breakfast", "Crispy dosa stuffed with spiced potato masala, served with sambar and chutney.", 70, "breakfast.jpg"),
    ("Pongal", "Breakfast", "Traditional ghee-roasted ven pongal with black pepper, cumin, and cashews.", 50, "breakfast.jpg"),
    ("Poori", "Breakfast", "Fluffy whole wheat deep-fried pooris served with potato masala.", 60, "breakfast.jpg"),
    ("Idiyappam", "Breakfast", "Steamed string hoppers served with coconut milk and vegetable kurma.", 50, "breakfast.jpg"),
    ("Puttu", "Breakfast", "Steamed cylindrical rice flour cake layered with grated coconut and kadala curry.", 60, "breakfast.jpg"),

    # Lunch
    ("South Indian Meals", "Lunch", "Traditional Tamil Nadu full meals with rice, sambar, rasam, poriyal, kootu, curd, and sweet.", 120, "lunch.jpg"),
    ("Mini Meals", "Lunch", "Compact South Indian lunch platter with sambar rice, curd rice, chapati, and poriyal.", 90, "lunch.jpg"),
    ("Sambar Rice", "Lunch", "Comforting lentil and vegetable rice cooked with aromatic Tamil Nadu sambar spices.", 60, "lunch.jpg"),
    ("Lemon Rice", "Lunch", "Tangy tempered rice flavored with fresh lemon juice, turmeric, and peanuts.", 50, "lunch.jpg"),
    ("Curd Rice", "Lunch", "Cool creamy yogurt rice tempered with mustard seeds, curry leaves, and pomegranate.", 50, "lunch.jpg"),
    ("Tomato Rice", "Lunch", "Spiced South Indian tomato pulao cooked with mint and whole spices.", 50, "lunch.jpg"),
    ("Chicken Biryani", "Lunch", "Aromatic Tamil Nadu style seeraga samba chicken biryani served with raita and brinjal gravy.", 150, "lunch.jpg"),
    ("Veg Biryani", "Lunch", "Fragrant spiced vegetable biryani served with onion raita and salna.", 120, "lunch.jpg"),
    ("Parotta", "Lunch", "Flaky layered Malabar-style parotta served with rich vegetable or chicken salna.", 60, "dinner.svg"),

    # Dinner
    ("Parotta", "Dinner", "Soft flaky layered parotta served hot with spicy salna.", 60, "dinner.svg"),
    ("Chapati", "Dinner", "Soft whole wheat flatbreads served with flavorful vegetable kurma.", 50, "dinner.svg"),
    ("Kothu Parotta", "Dinner", "Minced parotta stir-fried on the tawa with spices, onions, curry leaves, and salna.", 100, "dinner.svg"),
    ("Dosa", "Dinner", "Freshly roasted crispy dinner dosa served with two chutneys and hot sambar.", 50, "breakfast.jpg"),
    ("Kal Dosa", "Dinner", "Soft thick sponge dosa roasted on cast-iron tawa, served with sambar and chutney.", 60, "breakfast.jpg"),
    ("Idiyappam", "Dinner", "Light steamed string hoppers served with warm vegetable kurma.", 50, "breakfast.jpg"),
    ("Veg Fried Rice", "Dinner", "Wok-tossed rice with fresh vegetables, pepper, and soy seasoning.", 100, "dinner.svg"),
    ("Chicken Fried Rice", "Dinner", "Wok-tossed fried rice with tender chicken pieces, egg, and spices.", 130, "dinner.svg"),

    # Starters
    ("Gobi 65", "Starters", "Crispy spiced cauliflower florets tossed with curry leaves and green chilies.", 90, "starters.jpg"),
    ("Paneer 65", "Starters", "Golden fried marinated paneer cubes with South Indian 65 masala.", 120, "starters.jpg"),
    ("Mushroom Pepper Fry", "Starters", "Fresh button mushrooms sauteed with crushed black pepper, shallots, and curry leaves.", 120, "starters.jpg"),
    ("Baby Corn Fry", "Starters", "Crunchy spiced baby corn tossed with aromatic herbs and pepper.", 100, "starters.jpg"),
    ("Chicken 65", "Starters", "Classic Tamil Nadu style deep-fried spicy boneless chicken with curry leaves.", 130, "starters.jpg"),

    # Desserts and Sweets
    ("Gulab Jamun", "Desserts and Sweets", "Warm melt-in-mouth milk dumplings soaked in cardamom rose syrup.", 40, "desserts.jpg"),
    ("Payasam", "Desserts and Sweets", "Traditional South Indian vermicelli milk payasam with ghee-roasted cashews.", 40, "desserts.jpg"),
    ("Kesari", "Desserts and Sweets", "Rich semolina sweet infused with saffron, ghee, cashews, and raisins.", 35, "desserts.jpg"),
    ("Rasmalai", "Desserts and Sweets", "Soft cottage cheese patties soaked in chilled saffron-pistachio milk.", 60, "desserts.jpg"),

    # Drinks
    ("Fresh Lime Juice", "Drinks", "Refreshing freshly squeezed lime juice served chilled.", 40, "drinks.jpg"),
    ("Lemon Soda", "Drinks", "Sparkling sweet and salted fresh lemon soda.", 50, "drinks.jpg"),
    ("Rose Milk", "Drinks", "Chilled sweetened milk flavored with fragrant rose syrup.", 50, "drinks.jpg"),
    ("Badam Milk", "Drinks", "Rich almond-flavored milk topped with saffron and chopped nuts.", 60, "drinks.jpg"),
    ("Jigarthanda", "Drinks", "Famous Madurai cold dessert drink with almond gum, nannari syrup, and ice cream.", 70, "drinks.jpg"),
    ("Filter Coffee", "Drinks", "Authentic Kumbakonam degree filter coffee served in brass davara tumbler.", 30, "drinks.jpg"),
    ("Tea", "Drinks", "Hot aromatic South Indian milk tea brewed fresh.", 20, "drinks.jpg"),

    # Ice Cream
    ("Vanilla", "Ice Cream", "Classic creamy vanilla bean ice cream scoop.", 50, "sweets_bakery.svg"),
    ("Chocolate", "Ice Cream", "Rich velvety chocolate ice cream scoop.", 60, "sweets_bakery.svg"),
    ("Strawberry", "Ice Cream", "Sweet and fruity strawberry ice cream scoop.", 60, "sweets_bakery.svg"),
    ("Butterscotch", "Ice Cream", "Creamy butterscotch ice cream with crunchy praline bits.", 60, "sweets_bakery.svg"),

    # Cakes
    ("Chocolate Cake", "Cakes", "Moist layered chocolate sponge cake with chocolate ganache.", 80, "sweets_bakery.svg"),
    ("Black Forest Cake", "Cakes", "Classic chocolate sponge layered with whipped cream and cherries.", 90, "sweets_bakery.svg"),
    ("Vanilla Cake", "Cakes", "Light and fluffy vanilla sponge cake with buttercream frosting.", 70, "sweets_bakery.svg"),
    ("Red Velvet Cake", "Cakes", "Velvety crimson sponge cake with smooth cream cheese frosting.", 100, "sweets_bakery.svg"),
]


TABLES_DATA = [
    ("T1", 6, "Family Meeting", "Large rectangular wooden family table in quiet family dining area"),
    ("T2", 8, "Family Meeting", "Spacious round family table near window with cushioned seating"),
    ("T3", 6, "Family Meeting", "Cozy family booth with warm lighting"),
    ("T4", 4, "Friends Meeting", "Casual square table in lively central dining zone"),
    ("T5", 6, "Friends Meeting", "Group hangout table with bench seating"),
    ("T6", 4, "Friends Meeting", "Corner casual table for small friend groups"),
    ("T7", 6, "Business / Work Meeting", "Quiet executive table with power outlet and calm ambiance"),
    ("T8", 4, "Business / Work Meeting", "Private corner work table ideal for laptop & discussions"),
    ("T9", 8, "Business / Work Meeting", "Conference-style dining table in semi-private section"),
    ("T10", 2, "Couples Meeting", "Intimate candle-lit two-seater table by the garden window"),
    ("T11", 2, "Couples Meeting", "Cozy two-seater booth with warm burgundy accent"),
    ("T12", 2, "Couples Meeting", "Quiet corner table for two"),
]


def seed_database() -> None:
    """Populate initial admin, menu items, and restaurant tables if empty."""
    if not Admin.query.first():
        admin = Admin(username="admin", name="STR Admin")
        admin.set_password("admin123")
        db.session.add(admin)

    if not FoodItem.query.first():
        for name, category, desc, price, image in MENU_DATA:
            db.session.add(
                FoodItem(
                    name=name,
                    category=category,
                    description=desc,
                    price=price,
                    image=image,
                    is_available=True,
                )
            )

    if not RestaurantTable.query.first():
        for table_number, capacity, purpose, arrangement in TABLES_DATA:
            db.session.add(
                RestaurantTable(
                    table_number=table_number,
                    capacity=capacity,
                    purpose=purpose,
                    arrangement=arrangement,
                    is_active=True,
                )
            )

    db.session.commit()
