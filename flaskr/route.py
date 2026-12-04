from flask import (
    Blueprint, render_template, request, url_for, flash, redirect, g
)
from werkzeug.exceptions import abort

from flaskr.auth import login_required

import os
import requests
from flaskr.db import get_db
import bleach

bp = Blueprint('route', __name__)

url = "https://www.googleapis.com/books/v1/volumes"
key=os.environ["API_KEY"]

@bp.route('/', methods=["POST", "GET"], defaults={"book_lookup": ""})
@bp.route('/<book_lookup>', methods=["POST", "GET"])
@login_required
def index(book_lookup):
    if request.method=="POST":
        book_lookup=request.form.get('book_lookup')
    else:
        if(book_lookup==""):
            book_lookup="Python Programming"
    params={
        "key": key,
        "q": book_lookup
    }
    response = requests.get(url, params=params)
    books = []
    image_urls = []
    if(response.ok and response.text):
        data = response.json()
        for book in data.get("items", []):
            books.append(book)

            image_url=get_book_img(book)
            image_urls.append(image_url)

    return render_template('index/index.html', books=books, image_urls=image_urls, user_id=g.user['user_id'], book_lookup=book_lookup)

@bp.route('/book_view/<volume_id>')
@login_required
def book_view(volume_id):
    new_url=f"{url}/{volume_id}"
    params={"key": os.environ["API_KEY"]}
    user_id=g.user["user_id"]

    response = requests.get(f"{new_url}", params=params)

    if(not response.ok or not response.text):
        abort(404) #Render error template if book retrieval was unsuccessful.

    book_data=response.json()
    book_description=book_data["volumeInfo"].get("description", "")
    if(book_description!=""):
        book_description=bleach.clean(book_description, tags=['p', 'b', 'i', 'br', 'ul', 'li'])

    image_url=get_book_img(book_data)
    comments=get_book_comments(volume_id)
    rating=get_book_rating(volume_id)
    has_rated=get_has_user_rated(user_id, volume_id)
    user_rating=get_user_rating(has_rated, volume_id, user_id)
    return render_template('index/book_view.html', book=book_data, image_url=image_url, comments=comments, rating=rating, has_rated=has_rated, user_rating=user_rating, book_description=book_description)

@bp.route('/book_view/<volume_id>/comment', methods=["POST"])
@login_required
def add_comment(volume_id):
    body=request.form.get('comment_body', '').strip()
    user_id=g.user["user_id"]
    username=g.user["username"]

    if not body:
        flash('Comment cannot be empty')
        return redirect(url_for('route.book_view', volume_id=volume_id))

    db=get_db()
    db.execute(
        'INSERT INTO comments (author_id, author_name, volume_id, body) VALUES (?, ?, ?, ?)',
        (user_id, username, volume_id, body)
    )
    db.commit()
    return redirect(url_for('route.book_view', volume_id=volume_id))

@bp.route('/book_view/<volume_id>/add_rating', methods=["POST"])
@login_required
def add_rating(volume_id):
    user_id=g.user["user_id"]

    #Check to see if user has rated or not
    if(get_has_user_rated(user_id, volume_id)):
        return redirect(url_for('route.book_view', volume_id=volume_id))

    #User has not rated this book yet

    #Check that rating is in the acceptable range
    try:
        rating=int(request.form.get("rating", ""))
    except ValueError:
        rating=0
    if(rating<1 or rating>5):
        flash("Please choose a rating between 1 to 5 stars.")
        return redirect(url_for('route.book_view', volume_id=volume_id))

    db=get_db()

    try:
        query="INSERT INTO ratings (user_id, volume_id, rating) VALUES (?, ?, ?)"
        db.execute(query, (user_id, volume_id, rating))
        db.commit()
    except db.IntegrityError:
        pass #user already rated this book

    return redirect(url_for('route.book_view', volume_id=volume_id))



#Helper functions
def get_book_img(book):
    image_url=""
    image_links=book["volumeInfo"].get("imageLinks", {})

    if(image_links!={}):
        thumbnail = image_links.get("thumbnail", {})
        small_thumbnail = image_links.get("smallThumbnail", {})
        if(thumbnail != {}):
            image_url=thumbnail
        elif(small_thumbnail!={}):
            image_url=small_thumbnail

    return image_url

def get_book_comments(volume_id):
    db=get_db()
    query='SELECT * FROM comments WHERE volume_id = ?'
    comments=db.execute(query, (volume_id,)).fetchall()
    return comments

def get_book_rating(volume_id):
    db=get_db()
    query='SELECT AVG(rating) AS avg FROM ratings WHERE volume_id = ?'
    response=db.execute(query, (volume_id,)).fetchone()
    if(response == None or response["avg"] == None):
        return None
    else:
        return int(response["avg"] + 0.5)

def get_has_user_rated(user_id, volume_id):
    db=get_db()
    query="SELECT 1 FROM ratings WHERE user_id = ? AND volume_id = ?"
    response = db.execute(query, (user_id, str(volume_id),)).fetchone()

    return response is not None

def get_user_rating(has_rated, volume_id, user_id):
    if(not has_rated): 
        return 0
    else:
        db=get_db()
        query="SELECT rating FROM ratings WHERE user_id=? AND volume_id=?"
        response=db.execute(query, (user_id, volume_id,)).fetchone()
        if(response is None or response["rating"] is None):
            return 0
        else:
            return response["rating"]