import mysql.connector
from config import get_settings

def connect_db():

    # credentials come from script/.env (never hardcode the password here)
    settings = get_settings()

    try:
        connection = mysql.connector.connect(
            host=settings.mysql_host,
            port=settings.mysql_port,
            user=settings.mysql_user,
            password=settings.mysql_password,
            database=settings.mysql_database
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
    product_id = cursor.lastrowid
    print("Products inserted successfully!")
    print ("Product ID:", product_id)
    # close connection
    cursor.close()
    conn.close()
    return product_id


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

#add market analysis data into the database
def add_market_analysis(
    product_id, average_price, average_rating, trend_score, sentiment_score, demand_score, competition_score, marketability_score, marketability_status):
    conn= connect_db()
    cursor = conn.cursor()

    sql="""
    INSERT INTO market_analysis
    (product_id, average_price, average_rating, trend_score, sentiment_score, demand_score, competition_score, marketability_score, marketability_status)
    VALUES
    (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """

    values = (
        product_id,
        average_price,
        average_rating,
        trend_score,
        sentiment_score,
        demand_score,
        competition_score,
        marketability_score,
        marketability_status
    )

    cursor.execute(sql, values)
    conn.commit()
    print("Market analysis inserted successfully!")

    # close connection
    cursor.close()
    conn.close()

def view_market_analysis():

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM market_analysis")   # SQL command
    result = cursor.fetchall()  # get all rows

    print("\n----- MARKET ANALYSIS TABLE -----")

    for row in result:
        print(row)

    cursor.close()
    conn.close()


    #add ai recommendation data into the database
def add_recommendation(product_id, recommendation_text):

    conn= connect_db()
    cursor = conn.cursor()

    sql="""
    INSERT INTO recommendations
    (product_id, recommendation_text)
    VALUES
    (%s, %s)
    """

    values = (
        product_id,
        recommendation_text
    )

    cursor.execute(sql, values)
    conn.commit()
    print("AI Recommendation inserted successfully!")

    # close connection
    cursor.close()
    conn.close()
def view_recommendations():
    
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM recommendations")   # SQL command
    result = cursor.fetchall()  # get all rows

    print("\n----- RECOMMENDATIONS TABLE -----")

    for row in result:
        print(row)

    cursor.close()
    conn.close()

def add_staff_verification(product_id, staff_id, verification_result, remarks):

    conn= connect_db()
    cursor = conn.cursor()

    sql="""
    INSERT INTO staff_verification
    (product_id, staff_id, verification_result, remarks)
    VALUES
    (%s, %s, %s, %s)
    """

    values = (
        product_id,
        staff_id,
        verification_result,
        remarks
    )

    cursor.execute(sql, values)
    conn.commit()
    print("Staff Verification inserted successfully!")

    # close connection
    cursor.close()
    conn.close()

def view_staff_verification():
    
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM staff_verification")   # SQL command
    result = cursor.fetchall()  # get all rows

    print("\n----- STAFF VERIFICATION TABLE -----")

    for row in result:
        print(row)

    cursor.close()
    conn.close()

def view_product_dashboard():

    conn= connect_db()
    cursor = conn.cursor()

    sql = """
    SELECT 
        p.product_id,
        p.product_name,
        p.category,
        p.overall_status,
        m.marketability_score,
        m.marketability_status,
        r.recommendation_text,
        sv.remarks
        
    FROM products p
    LEFT JOIN market_analysis m 
        ON p.product_id = m.product_id
    LEFT JOIN recommendations r
        ON p.product_id = r.product_id
    LEFT JOIN staff_verification sv
        ON p.product_id = sv.product_id
    
    ORDER BY p.product_id DESC"""

    cursor.execute(sql)
    rows = cursor.fetchall()
    print("\n----- PRODUCT DASHBOARD -----")
    for row in rows:
        print(f"Product ID          : {row[0]}")
        print(f"Product Name        : {row[1]}")
        print(f"Category            : {row[2]}")
        print(f"Halal Status        : {row[3]}")
        print(f"Marketability Score : {row[4]}")
        print(f"Market Status       : {row[5]}")
        print(f"Recommendation      :")
        print(row[6])
        print(f"Staff Remarks       : {row[7]}")

    cursor.close()
    conn.close()

    
