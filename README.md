# Geogessr

## A project for finding coordinates from photos
The goal of the project is to help users determine a location from images. This project includes:
* A web application with user sign-up and sign-in
* An API for integrating with the service
* Balance management (credit top-ups and deductions)
* Image uploads
* A history of all tasks with details of credit usage

Predictions are made by the model:
https://huggingface.co/geolocal/StreetCLIP

## How to run the service
* Fill out the .env file using the .env.template template
* Run docker compose build
* Run docker compose up

## How to fill out .env
Most fields can be left as they are in .env.template
For the JWT token, you can get a key at https://jwtsecrets.com, use the HS256 algorithm, and choose any expiration time

## Running tests
From the app/ directory:
python3 -m pytest tests/ -v
Or using the script:
python3 tests.py