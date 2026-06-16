# NepaliKhana Django Online Food Delivery Website

## Project Structure

```text
fooddelivery/
|-- manage.py
|-- requirements.txt
|-- fooddelivery/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   |-- wsgi.py
|-- store/
|   |-- models.py
|   |-- views.py
|   |-- urls.py
|   |-- forms.py
|   |-- admin.py
|   |-- context_processors.py
|   |-- templates/store/
|   |-- static/store/css/style.css
|   |-- static/store/js/script.js
|   |-- static/store/images/
```

## Run in VS Code Terminal

```bash
cd fooddelivery
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/

## Admin

Open http://127.0.0.1:8000/admin/ and log in with your superuser.
Use Django Admin to add categories, foods, coupons, users, reviews, and update order status.

## Fix for no such table errors

If you see `django.db.utils.OperationalError: no such table: store_category`, stop the server with `Ctrl + C` and run:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

## Image Note

Food images are uploaded through Django Admin. A placeholder appears when no image is uploaded.
You can also place a hero image at:

store/static/store/images/hero-food.jpg
