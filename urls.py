from main import app
import user_operations as user

app.add_url_rule('/homepage', view_func=user.homepage)
app.add_url_rule('/', view_func=user.homepage)

app.add_url_rule('/category/<int:category_id>', view_func=user.view_category_products, methods=['GET'])

app.add_url_rule('/category/<int:category_id>/sub_category/<int:sub_category_id>', view_func=user.view_category_products, methods=['GET'])
app.add_url_rule('/product/<int:product_id>', view_func=user.view_product_details, methods=['GET'])
app.add_url_rule('/compare_products', view_func=user.compare_products, methods=['POST'])

app.add_url_rule('/login', view_func=user.login, methods=["GET", "POST"])
app.add_url_rule('/signup', view_func=user.signup, methods=["GET", "POST"])
app.add_url_rule('/logout', view_func=user.logout)