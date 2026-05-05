from flask import Flask, render_template, jsonify
import requests
import re

app = Flask(__name__)

# 👉 Replace with your ESP32 IP
ESP32_URL = "http://10.56.82.179/"

latest_light = None


# --------------------------
# 🔥 EXTRACT LIGHT FROM ESP32 RESPONSE
# --------------------------
def get_sensor_data():
    try:
        response = requests.get(ESP32_URL, timeout=3)
        text = response.text

        print("RAW DATA:", text)

        try:
            data = response.json()
            return float(data["light"])
        except:
            pass

        match = re.search(r'[Ll]ight[^0-9]*([0-9]+)', text)
        if match:
            return float(match.group(1))

        numbers = re.findall(r'\d+', text)
        for num in numbers:
            val = float(num)
            if val > 100:
                return val

        return None

    except Exception as e:
        print("Error:", e)
        return None


# --------------------------
# 🔥 CLASSIFICATION LOGIC
# --------------------------
def classify(light, mode):

    if mode == "heated":
        if light > 1150:
            return "GOOD"
        elif light > 700:
            return "MODERATE"
        else:
            return "BAD"

    else:
        if light > 700:
            return "GOOD"
        elif light > 550:
            return "BAD"
        else:
            return "MODERATE"


# --------------------------
# ROUTES
# --------------------------
@app.route('/')
def home():
    return render_template("index.html")


@app.route('/collect')
def collect():
    global latest_light

    latest_light = get_sensor_data()

    if latest_light is None:
        return jsonify({"status": "error"})

    return jsonify({
        "status": "ok",
        "light": latest_light
    })


@app.route('/result/<mode>')
def result(mode):
    global latest_light

    if latest_light is None:
        return jsonify({"result": "No Data"})

    quality = classify(latest_light, mode)

    return jsonify({
        "light": latest_light,
        "quality": quality
    })


# --------------------------
if __name__ == '__main__':
    app.run(debug=True)