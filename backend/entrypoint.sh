#!/bin/sh
set -e
python manage.py migrate --noinput
python manage.py seed_plans
python manage.py runserver 0.0.0.0:8000
