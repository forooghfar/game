from django.shortcuts import render
import random
from django.shortcuts import render, redirect
from django.http import HttpResponse
import requests

# لیست شهرهای نمونه همراه با مختصات جغرافیایی (Latitude, Longitude)
CITIES = [
    {'name': 'تهران', 'lat': 35.6892, 'lon': 51.3890},
    {'name': 'توکیو', 'lat': 35.6762, 'lon': 139.6503},
    {'name': 'لندن', 'lat': 51.5074, 'lon': -0.1278},
    {'name': 'سیدنی', 'lat': -33.8688, 'lon': 151.2093},
    {'name': 'قاهره', 'lat': 30.0444, 'lon': 31.2357},
    {'name': 'نیویورک', 'lat': 40.7128, 'lon': -74.0060},
    {'name': 'مسکو', 'lat': 55.7558, 'lon': 37.6173},
    {'name': 'دبی', 'lat': 25.2048, 'lon': 55.2708},
]

def get_city_temp(city_dict):
    """دریافت دمای لحظه‌ای یک شهر"""
    url = 'https://api.open-meteo.com/v1/forecast'
    params = {
        'latitude': city_dict['lat'],
        'longitude': city_dict['lon'],
        'current_weather': 'true'
    }
    try:
        res = requests.get(url, params=params, timeout=5)
        if res.status_code == 200:
            return res.json().get('current_weather', {}).get('temperature')
    except requests.RequestException:
        return None
    return None

def start_game(request):
    """شروع بازی جدید و مقداردهی اولیه نشست (Session)"""
    city1, city2 = random.sample(CITIES, 2)
    
    request.session['score'] = 0
    request.session['city1'] = city1
    request.session['temp1'] = get_city_temp(city1)
    request.session['city2'] = city2
    request.session['game_over'] = False
    
    return redirect('play_game')

def play_game(request):
    """نمایش صفحه اصلی بازی و پردازش حدس کاربر"""
    # اگر بازی هنوز شروع نشده باشد، شروع اولیه انجام می‌شود
    if 'score' not in request.session:
        return redirect('start_game')

    city1 = request.session.get('city1')
    temp1 = request.session.get('temp1')
    city2 = request.session.get('city2')
    score = request.session.get('score', 0)
    game_over = request.session.get('game_over', False)
    message = ""

    if request.method == 'POST' and not game_over:
        guess = request.POST.get('guess')  # مقدار 'higher' یا 'lower'
        temp2 = get_city_temp(city2)

        if temp2 is not None and temp1 is not None:
            # بررسی درست بودن حدس کاربر
            is_correct = (guess == 'higher' and temp2 >= temp1) or (guess == 'lower' and temp2 <= temp1)
            
            if is_correct:
                score += 1
                request.session['score'] = score
                message = f"آفرین! دمای {city2['name']} ({temp2}°C) بود."
                
                # شهر دوم به شهر اول تبدیل شده و شهر جدیدی انتخاب می‌شود
                request.session['city1'] = city2
                request.session['temp1'] = temp2
                
                # انتخاب شهر جدید که تکراری نباشد
                available_cities = [c for c in CITIES if c['name'] != city2['name']]
                new_city2 = random.choice(available_cities)
                request.session['city2'] = new_city2
            else:
                request.session['game_over'] = True
                message = f"اشتباه شد! دمای {city2['name']} ({temp2}°C) بود. بازی تمام شد."
        else:
            message = "خطا در دریافت اطلاعات آب‌وهوا. دوباره تلاش کنید."

        # بارگیری مجدد داده‌های به‌روز شده نشست
        city1 = request.session.get('city1')
        temp1 = request.session.get('temp1')
        city2 = request.session.get('city2')
        game_over = request.session.get('game_over', False)

    return render(request, 'game/play.html', {
        'city1': city1,
        'temp1': temp1,
        'city2': city2,
        'score': score,
        'game_over': game_over,
        'message': message
    })
# Create your views here.
