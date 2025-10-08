from flask import Flask, render_template, request, jsonify
import os
import requests
from datetime import datetime, timedelta, time

app = Flask(__name__)

DateMapper = {
  'M' : 0,
  'T' : 1,
  'W' : 2,
  'R' : 3,
  'F' : 4,
  'S' : 5,
  'U' : 6
}
# "CS225" : (2024-04-01 11:35:40, JSONbody)
cache = ""
expirationTime = datetime.strptime('2020-01-01 01:00:00', '%Y-%d-%m %H:%M:%S')
# Route for "/" (frontend):
@app.route('/')
def index():
  return render_template("index.html")



# Route for "/weather" (middleware):
@app.route('/weather', methods=["POST"])
def POST_weather():
  global expirationTime
  global cache
  server_route = os.getenv("COURSES_MICROSERVICE_URL")
  course = request.form["course"]
  # ...
  course = course.replace(' ', '')
  subject = course.upper().rstrip('0123456789')
  
  number = course[len(subject):]
  course = "{}{}".format(subject, number)
  # if course in cache.keys():
  #   print(cache.keys())
  #   return cache[course][1], 200
  # print("{}/{}/{}".format('http://127.0.0.1:34000',subject,number))
  courseInfo = requests.get("{}/{}/{}".format(server_route,subject,number))
  if courseInfo.status_code != 200:
    return jsonify(error = "Course not found"), 400
  days = [*(courseInfo.json()['Days of Week'])] # list of the meeting days
  today = datetime.today().weekday()
  currentTime = datetime.now() # "2022-10-25 02:00:00"
  
  nextClassMeeting = DateMapper[days[0]]
  meetingTime = courseInfo.json()['Start Time']
  meetingTime = datetime.strptime(meetingTime, "%I:%M %p")
  # loop thru to find either the first day that comes after today
  # or if no days exist, the next meeting should be the first day of the week
  daysUntilNextClass = 0
  sameDayButEarlier = currentTime.hour < meetingTime.hour
  for i in range(len(days)):
    if DateMapper[days[i]] == today and sameDayButEarlier:
      nextClassMeeting = DateMapper[days[i]]
      break
    if DateMapper[days[i]] > today:
      nextClassMeeting = DateMapper[days[i]]
      break
  if (nextClassMeeting == today and not sameDayButEarlier) or nextClassMeeting < today:
    daysUntilNextClass = nextClassMeeting + 7 - today
  else:
    daysUntilNextClass = nextClassMeeting - today
  # print(currentTime)
  nextClassDay = currentTime + timedelta(days=daysUntilNextClass)
  # print("Next Class: ", nextClassDay)

  
  
  # print(meetingTime)
  
  # print(meetingTime)``
  nextClass = nextClassDay.replace(hour=meetingTime.hour, minute=meetingTime.minute, second=0, microsecond=0)
  tmpNextClass = nextClass.replace(minute=0, second=1)
  tmpCurrentTime = currentTime.replace(minute=0, second=0)
  # print(tmpNextClass)
  # print(tmpCurrentTime)
  # print(tmpNextClass-tmpCurrentTime)
  differenceInHours = int((tmpNextClass - tmpCurrentTime).total_seconds()/3600.0)
  print(differenceInHours)

  
  if currentTime > expirationTime:
    cache = requests.get('https://api.weather.gov/gridpoints/ILX/96,72/forecast/hourly').json()['properties']['periods']
    expirationTime = currentTime + timedelta(hours=1)
  

  forecastTimeEntry = nextClass.replace(minute=0, second=0)
  forecastTimeEntry = str(forecastTimeEntry)
  nextClass = str(nextClass)
  shortfor = temper = 'forecast unavailable'
  # don't 
  if differenceInHours <= 144:
    print(differenceInHours)
    temper = cache[differenceInHours]['temperature']
    print(temper)
    shortfor = cache[differenceInHours]['shortForecast']
    print(shortfor)
    
    
  to_json = jsonify(course = "{} {}".format(subject, number), nextCourseMeeting = nextClass, forecastTime = forecastTimeEntry, temperature = temper, shortForecast = shortfor)
  print(to_json.data)
  return to_json, 200


@app.route('/weatherCache')
def get_cached_weather():
  global cache
  global expirationTime
  # check if the cache is valid and return the weather data as stored in the cache
  # if cache is not valid, return empty json
  
  # ...
  if len(cache) == 0:
    return jsonify({}), 200
  timeNow = datetime.now()
  if timeNow > expirationTime:
    return jsonify({}), 200
    
  return jsonify(cache), 200
