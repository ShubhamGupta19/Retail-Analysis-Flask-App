
from flask import Flask, flash, request, redirect, sessions, url_for, render_template, request, session, abort, make_response
from numpy import product
from pandas.core.frame import DataFrame
from werkzeug.utils import secure_filename
import pymongo
import certifi
import pyodbc
#from pymongo import MongoClient
import bcrypt
# from pymongo import Connection
from bson.objectid import ObjectId
#from pymongo import ObjectId
from gridfs import GridFS
from gridfs.errors import NoFile
from io import StringIO
import os
from werkzeug.wrappers import response
import pandas as pd
import json,csv
import codecs
ALLOWED_EXTENSIONS = set(['csv'])

UPLOAD_FOLDER = 'static\\uploads\\'

session_dict = {
    "first_name": "",
    "last_name": "",
    "email": "",
    "username": "",
    "file_name": "",
    "word_count": "",
    "total_path": ""

}

download_path = "x"


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


app = Flask(__name__)


def required_setting(name):
    value = os.environ.get(name)
    if not value or not value.strip():
        raise RuntimeError(f"Set {name} before starting the app.")
    return value


app.secret_key = required_setting("FLASK_SECRET_KEY")
app.config["MONGO_URI"] = required_setting("MONGO_URI")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
sql_connection_string = required_setting("SQLSERVER_CONNECTION_STRING")

mongo_options = {}
if app.config["MONGO_URI"].startswith("mongodb+srv://"):
    mongo_options["tlsCAFile"] = certifi.where()
mongo = pymongo.MongoClient(app.config["MONGO_URI"], **mongo_options)
db = mongo.readwords
fs = GridFS(db)
#db = mongo.get_database('readwords')
record = db.readfilecount


# Database Connection
connection = pyodbc.connect(sql_connection_string)# Creating Cursor
cursor = connection.cursor()
cursor.fast_executemany = True

@app.route('/')
def home():
    return render_template('home.html')


@app.route('/index')
def index():
    if 'username' in session:
        return render_template('index.html', user_name=session['username'])
    return render_template('home.html')


@app.route("/login", methods=["POST", "GET"])
def login():
    message = 'Please login to your account'
    if "username" in session:
        return redirect(url_for("index"))

    if request.method == "POST":
        session.permanent = False
        username = request.form.get("username")
        password = request.form.get("password")

        user_found = record.find_one({"username": username})
        print(user_found)
        if user_found:
            user_val = user_found['username']
            passwordcheck = user_found['password']
            session_dict['first_name'] = user_found['first_name']
            session_dict['last_name'] = user_found['last_name']
            session_dict['email'] = user_found['email']
            session_dict['username'] = user_found['username']
            if bcrypt.checkpw(password.encode('utf-8'), passwordcheck):

                session["username"] = user_val
                return redirect(url_for('index'))
            else:
                if "username" in session:

                    return redirect(url_for("index"))

                message = 'Wrong password'
                return render_template('login.html', message=message)
        else:
            message = 'Email not found'
            return render_template('login.html', message=message)
    return render_template('login.html', message=message)


@app.route('/registration/', methods=['POST', 'GET'])
def registration():
    if "username" in session:
        return render_template('index.html')

    error_message = ""
    if request.method == 'POST':
        db = mongo.readwords
        users = db.readfilecount
        existing_user = users.find_one({'username': request.form['username']})
        existing_email = users.find_one({'email': request.form['email']})

        if existing_user is None and existing_email is None:
            if request.form['password'] != request.form['confirm_password']:
                flash("Passwords Doesn't Match!")
                return render_template('registration.html')

            hashpass = bcrypt.hashpw(
                request.form['password'].encode('utf-8'), bcrypt.gensalt())
            users.insert_one({
                'first_name': request.form['first_name'],
                'last_name': request.form['last_name'],
                'email': request.form['email'],
                'username': request.form['username'],
                'password': hashpass
            })

            return redirect(url_for('login'))
        #error_message="That username already exists!"
        flash("That username already exists!")
        return render_template('registration.html')

    return render_template('registration.html')


# @app.route('/index/upload/', methods=['GET', 'POST'])
# def upload_file():
#     if request.method == 'POST':
#         file = request.files['file']
#         if file and allowed_file(file.filename):
#             filename = secure_filename(file.filename)
#             user_dir = os.path.join(
#                 app.config['UPLOAD_FOLDER'], session['username'])
#             if os.path.exists(user_dir):
#                 # path where the file is stored
#                 file.save(os.path.join(user_dir, filename))

#             else:
#                 os.mkdir(user_dir)
#                 file.save(os.path.join(user_dir, filename))
#                 print("File Saved 2")
#             file_dir = os.path.join(user_dir, filename)
#             file_dir = file_dir.replace('\\', '?')

#             return redirect(url_for('viewfilecount', file_name=file_dir))
#         else:
#             flash("Invalid Extension")
#             return render_template('index.html')
#     flash("No file Loaded!")
#     return render_template('index.html')


@app.route('/result/<file_name>/')
def viewfilecount(file_name):
    file_name = file_name.replace('?', '/')
    session['file_name'] = file_name
    #file_name = file_name.replace('\\', '/')
    if "username" not in session:
        return redirect(url_for("home"))
    if os.path.exists(file_name):
        print("File Exists")
        print(file_name)

        with open(file_name, 'r', encoding='utf-8') as f:
            content = f.read()
            contents_split = content.split()
            wordcount = len(contents_split)
            print(wordcount)
            split_file_name = file_name.split('/')
            session_dict['file_name'] = split_file_name[-1]
            session_dict['word_count'] = wordcount
            session_dict['total_path'] = file_name
            download_path = file_name
            print(download_path)
            print(session_dict)
    return render_template('result.html', session_dict=session_dict, filename=download_path, user_name=session['username'])


@app.route("/download/")
def download_file():
    print("Hello " + session_dict['total_path'])
    return send_file(session_dict['total_path'], as_attachment=True, environ=request.environ)


@app.route("/logout", methods=["POST", "GET"])
def logout():
    if "username" in session:
        session.pop("username", None)
        return render_template("login.html")
    else:
        return render_template('index.html')


@app.route("/CustomerEngagement")
def customerengagement():
    return render_template('customerEngagement.html')


@app.route("/index/search")
def searchpage():
    return render_template("searchhshd.html")


@app.route("/index/upload")
def uploadpage():
    return render_template("uploaddata.html")


@app.route("/index/searchnumber", methods=["GET", "POST"])
def searchhshd():
    if request.method == 'POST':
        HshdNumber = request.form['hshd']
        if HshdNumber:
            sqlSearchQuery = "select HOUSEHOLDS.HSHD_NUM, BASKET_NUM, PURCHASE, PRODUCTS.PRODUCT_NUM, DEPARTMENT, COMMODITY, SPEND, UNITS, STORE_R, WEEK_NUM, YEAR, L, AGE_RANGE, MARITAL, INCOME_RANGE, HOMEOWNER, HSHD_COMPOSITION, HH_SIZE, CHILDREN FROM HOUSEHOLDS, TRANSACTIONS, PRODUCTS WHERE HOUSEHOLDS.HSHD_NUM =" + \
                HshdNumber + "AND HOUSEHOLDS.HSHD_NUM = TRANSACTIONS.HSHD_NUM AND TRANSACTIONS.PRODUCT_NUM = PRODUCTS.PRODUCT_NUM"
            print(sqlSearchQuery)
            cursor.execute(sqlSearchQuery)
            data = cursor.fetchall()
        else:
            flash("Enter a value!")
            return render_template('searchhshd.html')

    return render_template('searchhshd.html', data=data)



@app.route("/uploadfiles/", methods=["GET", "POST"])
def uploaddata():
    if request.method == "POST":
        householdfile = request.files['householdfile']
        transactionfile = request.files['transactionfile']
        productsfile = request.files['productsfile']
        if householdfile and allowed_file(householdfile.filename) and transactionfile and allowed_file(transactionfile.filename) and productsfile and allowed_file(productsfile.filename):
            householddata = pd.read_csv(householdfile)
            transactiondata = pd.read_csv(transactionfile)
            productsdata = pd.read_csv(productsfile)

            householddf = pd.DataFrame(householddata)
            transactiondf = pd.DataFrame(transactiondata)
            productsdf = pd.DataFrame(productsdata)
            print(householddata)
            print(householddf.columns)
            
            householdinsert=" INSERT INTO HOUSEHOLDS(HSHD_NUM,L,AGE_RANGE,MARITAL,INCOME_RANGE,HOMEOWNER,HSHD_COMPOSITION,HH_SIZE,CHILDREN) VALUES (?,?,?,?,?,?,?,?,?)"
            
            cursor.executemany(householdinsert,householddf.values.tolist())
           
            
            # print(householddf.columns)
            # for row in householddf.itertuples():
            #      cursor.execute('''
            #      INSERT INTO HOUSEHOLDS(HSHD_NUM,L,AGE_RANGE,MARITAL,INCOME_RANGE,HOMEOWNER,HSHD_COMPOSITION,HH_SIZE,CHILDREN) VALUES (?,?,?,?,?,?,?,?,?)
            #      ''',
            #      row.HSHD_NUM,
            #      row.L,
            #      row.AGE_RANGE,
            #      row.MARITAL,
            #      row.INCOME_RANGE,
            #      row.HOMEOWNER,
            #      row.HSHD_COMPOSITION,
            #      row.HH_SIZE,
            #      row.CHILDREN
            #      )
           
            # print(productsdf.columns)

            # for row in productsdf.itertuples():
            #      cursor.execute('''
            #      INSERT INTO PRODUCTS(PRODUCT_NUM,DEPARTMENT,COMMODITY,BRAND_TY,NATURAL_ORGANIC_FLAG) VALUES (?,?,?,?,?)
            #      ''',
            #      row.PRODUCT_NUM,
            #      row.DEPARTMENT,
            #      row.COMMODITY,
            #      row.BRAND_TY,
            #      row.NATURAL_ORGANIC_FLAG,
            #      )

           
            # reader = csv.reader(codecs.iterdecode(productsfile, 'utf-8'))
           
            # products_insert = 'INSERT INTO products(PRODUCT_NUM, DEPARTMENT, COMMODITY,brand_type,NATURAL_ORGANIC_FLAG) VALUES '
            # if reader:
            #     tablename='PRODUCTS'
            #     for row in reader:
            #         products_insert += '{},'.format(tuple(row))
            #     products_insert = products_insert[:len(products_insert) - 1]
            #     cursor.execute(products_insert)

           
            # reader = csv.reader(codecs.iterdecode(request.files['file'], 'utf-8'))
           
            # households_insert = 'INSERT INTO households(HSHD_NUM,L,AGE_RANGE,MARITAL,INCOME_RANGE,HOMEOWNER,HSHD_COMPOSITION,HH_SIZE,CHILDREN) VALUES '
            # if reader:
            #     tablename='HOUSEHOLDS'
            #     for row in reader:
            #         households_insert += '{},'.format(tuple(row))
            #     households_insert = households_insert[:len(households_insert) - 1]
            #     cursor.execute(households_insert)

           
            # tablename='TRANSACTIONS'
            # sheet = transactionfile.read()
            # transactions_insert = 'INSERT INTO transactions (BASKET_NUM, HSHD_NUM, purchase_, PRODUCT_NUM, SPEND,UNITS,store_r,WEEK_NUM,YEAR) VALUES '
            # for line in csv.DictReader(sheet.decode().splitlines(), skipinitialspace=True):
            #     transactions_insert += '{},'.format((list(line.values())[0], list(line.values())[1], list(line.values())[2], list(line.values())[3],list(line.values())[4],list(line.values())[5],list(line.values())[6],list(line.values())[7],list(line.values())[8], ))
            # transactions_insert = transactions_insert[:len(transactions_insert) - 1]
            # cursor.execute(transactions_insert)

            flash("The datasets have been uploaded")
            return render_template("uploaddata.html")
        else:
            flash("Invalid Extention")
            return render_template("uploaddata.html")


@app.route("/sampledatapullll")
def sampledatapullll():
    return render_template("sampledatapull.html")

@app.route("/sampledatapull", methods=["GET","POST"])
def sampledatapull():
    if request.method=="POST":

        cursor.execute("select HOUSEHOLDS.HSHD_NUM, BASKET_NUM, PURCHASE, PRODUCTS.PRODUCT_NUM, DEPARTMENT, COMMODITY, SPEND, UNITS, STORE_R, WEEK_NUM, YEAR, L, AGE_RANGE, MARITAL, INCOME_RANGE, HOMEOWNER, HSHD_COMPOSITION, HH_SIZE, CHILDREN FROM HOUSEHOLDS, TRANSACTIONS, PRODUCTS WHERE HOUSEHOLDS.HSHD_NUM = 10 AND HOUSEHOLDS.HSHD_NUM = TRANSACTIONS.HSHD_NUM AND TRANSACTIONS.PRODUCT_NUM = PRODUCTS.PRODUCT_NUM")
        data2=cursor.fetchall()
        print(data2)
    return render_template("sampledatapull.html", data2=data2)


if __name__ == "__main__":
    app.run(host="127.0.0.1", debug=False)
