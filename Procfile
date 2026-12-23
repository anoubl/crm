web: python manage.py migrate --noinput && python manage.py collectstatic --noinput && python manage.py seed_crm && gunicorn crm_project.wsgi --bind 0.0.0.0:$PORT
