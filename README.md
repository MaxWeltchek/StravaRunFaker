<h1 align="center">
    Strava Run Faker
</h1>

## What it does
Strava Run Faker is a free, open source alternative to the website [fakemy.run](https://fakemy.run)
* **Road Snapping:** Draw a route with nodes and snap a path directly to roads
* **Heart Rate Generation:** Generate fake heart rate data with noise and speed correlation
* **Speed:** Change the speed of your run

## Quick Start
1. Clone the repository
2. In a python virtual environment start the server; _requires flask_
    - python3 -m flask run --port 5000
3. Open the webpage in a browser at the url flask provided
4. Select your points, snap them to a road, tune your generation settings, and download your GPX file
   - _note: raw gpx files contain a header that, when read, can be used to determine that the file was created through means other than an app like strava, this metadata disapears if you upload it to a site such as strava, including if it is redownloaded from that site_

## Maintaining
This software is provided as is, no claim of its efficacy compared to any other services is made  
Any issues can be opened as github issues
