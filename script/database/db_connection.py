import mysql.connector

def connect_db():

    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="Melaka@1",
            database="halalinsight_db"
        )

        print("Database Connected Successfully!")

        return connection

    except mysql.connector.Error as err:

        print("Database Connection Failed")
        print(err)

        return None


conn = connect_db()


#insert user data into the database
def add_user(name, email, password, role):

    # connect database
    conn = connect_db()

    # cursor is used to run SQL command
    cursor = conn.cursor()

    # SQL query
    sql = """
    INSERT INTO users
    (name, email, password, role)
    VALUES
    (%s, %s, %s, %s)
    """

    # values to insert
    values = (
        name,
        email,
        password,
        role
    )

    # execute query
    cursor.execute(sql, values)

    # save changes
    conn.commit()

    print("User inserted successfully!")

    # close connection
    cursor.close()
    conn.close()


#view all users from the database
def view_users():

    conn = connect_db()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")   # SQL command

    result = cursor.fetchall()  # get all rows

    print("\n----- USERS TABLE -----")

    for row in result:
        print(row)

    cursor.close()
    conn.close()


#add product data into the database
def add_product(distributor_id, product_name, category, image_path , ingredient_text, overall_status):

    conn= connect_db()
    cursor = conn.cursor()

    sql="""
    INSERT INTO products
    (distributor_id, product_name, category, image_path, ingredient_text, overall_status)
    VALUES
    (%s, %s, %s, %s, %s, %s)
    """

    values = (
        distributor_id,
        product_name,
        category,
        image_path,
        ingredient_text,
        overall_status
    )

    cursor.execute(sql, values)
    conn.commit()
    print("Products inserted successfully!")

    # close connection
    cursor.close()
    conn.close()


#view all products from the database
def view_products():

    conn = connect_db()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products")   # SQL command

    result = cursor.fetchall()  # get all rows

    print("\n----- PRODUCTS TABLE -----")

    for row in result:
        print(row)

    cursor.close()
    conn.close()


    #add ingredients data into the database
def add_ingredient(product_id, ingredient_name, predicted_status, confidence_score):

    conn= connect_db()
    cursor = conn.cursor()

    sql="""
    INSERT INTO ingredient_results
    (product_id, ingredient_name, predicted_status, confidence_score)
    VALUES
    (%s, %s, %s, %s)
    """

    values = (
        product_id,
        ingredient_name,
        predicted_status,
        confidence_score
    )

    cursor.execute(sql, values)
    conn.commit()
    print("Ingredients inserted successfully!")

    # close connection
    cursor.close()
    conn.close()


    #view all ingredients from the database
def view_ingredients():

    conn = connect_db()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM ingredient_results")   # SQL command

    result = cursor.fetchall()  # get all rows

    print("\n----- INGREDIENT RESULTS TABLE -----")

    for row in result:
        print(row)

    cursor.close()
    conn.close()


  #testing
# add_user(
#     "Chong",
#     "chong@gmail.com",
#     "123",
#     "Staff"
# )

# view_users()
# add_product(
#     1,
#     "Betagen",
#     "Drink",
#     "8850393800440.jpg",
#     "milk,sugar",
#     "Halal"
# )
# view_products()

add_ingredient(
    1,
    "sugar",
    "Halal",
    60.52
)

add_ingredient(
    1,
    "sucralose",
    "Doubtful",
    52.84
)
view_ingredients()