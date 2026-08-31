import os
import joblib
import numpy as np
import matplotlib
matplotlib.use('Agg')  # no GUI backend needed for web
import matplotlib.pyplot as plt
import io
import base64
from django.conf import settings
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

ML_MODEL_DIR = os.path.join(settings.BASE_DIR, 'ml_model')

# ── Clinical model ─────────────────────────────────────────
model = joblib.load(os.path.join(ML_MODEL_DIR, 'model.pkl'))
scaler = joblib.load(os.path.join(ML_MODEL_DIR, 'scaler.pkl'))

# ── Public model ───────────────────────────────────────────
model_public = joblib.load(os.path.join(ML_MODEL_DIR, 'model_public.pkl'))
scaler_public = joblib.load(os.path.join(ML_MODEL_DIR, 'scaler_public.pkl'))
threshold_public = joblib.load(os.path.join(ML_MODEL_DIR, 'threshold_public.pkl'))


def predict_clinical(data):
    sex_enc = 1 if data['sex'] == "M" else 0
    cp_map = {"ATA": 0, "ASY": 1, "NAP": 2, "TA": 3}
    ecg_map = {"LVH": 0, "Normal": 1, "ST": 2}
    ea_enc = 1 if data['exercise_angina'] == "Y" else 0
    slope_map = {"Down": 0, "Flat": 1, "Up": 2}

    input_data = np.array([[
        data['age'], sex_enc, cp_map[data['chest_pain_type']],
        data['resting_bp'], data['cholesterol'], int(data['fasting_bs']),
        ecg_map[data['resting_ecg']], data['max_hr'], ea_enc,
        data['oldpeak'], slope_map[data['st_slope']]
    ]])

    input_scaled = scaler.transform(input_data)
    prediction = model.predict(input_scaled)[0]
    probability = model.predict_proba(input_scaled)[0][1]

    return int(prediction), float(probability)


def predict_public(data):
    bmi = data['weight'] / ((data['height'] / 100) ** 2)

    smoking_enc = 1 if data['smoking'] == "Yes" else 0
    alcohol_enc = 1 if data['alcohol'] == "Yes" else 0
    stroke_enc = 1 if data['stroke'] == "Yes" else 0
    diff_walking_enc = 1 if data['diff_walking'] == "Yes" else 0
    sex_enc = 1 if data['sex'] == "Male" else 0

    age_categories = ["18-24", "25-29", "30-34", "35-39", "40-44",
                       "45-49", "50-54", "55-59", "60-64", "65-69",
                       "70-74", "75-79", "80 or older"]
    age_enc = age_categories.index(data['age_category'])

    diabetic_map = {"No": 0, "No, borderline diabetes": 1, "Yes": 2, "Yes (during pregnancy)": 3}
    diabetic_enc = diabetic_map[data['diabetic']]

    phys_act_enc = 1 if data['physical_activity'] == "Yes" else 0

    gen_health_map = {"Excellent": 0, "Fair": 1, "Good": 2, "Poor": 3, "Very good": 4}
    gen_health_enc = gen_health_map[data['gen_health']]

    input_data = np.array([[
        bmi, smoking_enc, alcohol_enc, stroke_enc,
        data['physical_health'], data['mental_health'], diff_walking_enc,
        sex_enc, age_enc, diabetic_enc, phys_act_enc,
        gen_health_enc, data['sleep_time']
    ]])

    input_scaled = scaler_public.transform(input_data)
    probability = model_public.predict_proba(input_scaled)[0][1]
    prediction = 1 if probability >= threshold_public else 0

    return int(prediction), float(probability), float(bmi)


def generate_gauge_chart(probability, prediction):
    """Returns a base64-encoded PNG string of the risk gauge."""
    fig, ax = plt.subplots(figsize=(5, 3), subplot_kw={'projection': None})

    color = "red" if prediction == 1 else "green"
    value = probability * 100

    ax.barh(0, 100, color="lightgreen", height=0.5)
    ax.barh(0, 100, left=40, color="yellow", height=0.5)
    ax.barh(0, 30, left=70, color="lightcoral", height=0.5)
    ax.barh(0, value, color=color, height=0.25)

    ax.set_xlim(0, 100)
    ax.set_ylim(-1, 1)
    ax.set_yticks([])
    ax.set_xlabel("Risk %")
    ax.set_title(f"Risk: {value:.1f}%", fontsize=14, fontweight='bold')

    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close(fig)
    buf.seek(0)
    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
    return image_base64


def get_recommendations_clinical(age, cholesterol, resting_bp, max_hr, exercise_angina, prediction):
    diet = []
    exercise = []

    if prediction == 1:
        diet.append("Avoid fried foods, processed snacks, and fast food")
        diet.append("Limit red meat to once a week maximum")
        diet.append("Avoid alcohol and smoking completely")

        if cholesterol > 200:
            diet.append(f"Cholesterol {cholesterol} mg/dl (High) — avoid ghee, butter, full-fat dairy")
            diet.append("Eat oats, flaxseeds, walnuts, fatty fish (salmon/mackerel)")
        else:
            diet.append("Cholesterol okay — maintain current diet habits")

        if resting_bp > 130:
            diet.append(f"BP {resting_bp} mmHg (High) — reduce salt intake drastically")
            diet.append("Eat bananas, spinach, beets (potassium-rich foods)")
        else:
            diet.append("BP manageable — keep monitoring regularly")

        diet.append("Eat more fruits and vegetables — at least 5 servings daily")
        diet.append("Include garlic, turmeric, ginger — natural heart protectors")
        diet.append("Green tea 1-2 cups daily")
        diet.append("Stay hydrated — 8-10 glasses of water daily")

        if exercise_angina == "Y":
            exercise.append("Exercise-induced angina — consult doctor before exercising")
        if max_hr < 120:
            exercise.append("Low max heart rate — start very slowly")
        if age > 55:
            exercise.append("Light walking 20-30 mins daily")
            exercise.append("Yoga and pranayama 30 mins daily")
            exercise.append("Swimming — excellent low-impact cardio")
        else:
            exercise.append("Brisk walking 30-40 mins daily")
            exercise.append("Cycling or swimming 3-4 times per week")
            exercise.append("Yoga and stretching 20 mins daily")

        exercise.append("Avoid heavy weightlifting or high-intensity workouts")
        exercise.append("Best time: early morning or evening")
        exercise.append("Always consult your doctor before starting any exercise routine")

    else:
        diet.append("You're doing well — maintain a balanced healthy diet")
        if cholesterol > 180:
            diet.append(f"Cholesterol {cholesterol} mg/dl — monitor it")
        if resting_bp > 120:
            diet.append(f"BP {resting_bp} mmHg — watch salt intake")
        diet.append("Include lean proteins: eggs, fish, legumes, chicken")
        diet.append("Stay hydrated — 8 glasses of water daily")
        diet.append("Limit junk food to once a week")

        exercise.append("30-45 mins moderate exercise 5 days a week")
        exercise.append("Mix cardio and strength training")
        if age > 50:
            exercise.append("Focus on low-impact: walking, swimming, cycling")
        else:
            exercise.append("Play sports: football, badminton, cricket")
        exercise.append("Aim for 150 mins of moderate activity per week")

    return diet, exercise


def get_recommendations_public(bmi, smoking, physical_activity, sleep_time, diabetic, prediction):
    diet = []
    exercise = []

    if prediction == 1:
        diet.append("Avoid fried foods, processed snacks, and fast food")
        diet.append("Limit red meat to once a week maximum")
        diet.append("Avoid alcohol completely")

        if smoking == "Yes":
            diet.append("Quit smoking immediately — smoking doubles heart disease risk")

        if bmi > 30:
            diet.append(f"BMI {bmi:.1f} (Obese) — reduce portion sizes, avoid sugary drinks")
            diet.append("Eat more protein and fiber to feel full longer")
        elif bmi > 25:
            diet.append(f"BMI {bmi:.1f} (Overweight) — reduce processed foods and sugar")

        if diabetic == "Yes":
            diet.append("Diabetic — avoid sweets, white rice, white bread")
            diet.append("Choose brown rice, whole wheat, millets instead")

        diet.append("Eat more fruits and vegetables — 5 servings daily")
        diet.append("Include garlic, turmeric, ginger")
        diet.append("Green tea 1-2 cups daily")
        diet.append("Stay hydrated — 8-10 glasses of water daily")
        diet.append("Meal plan: oats breakfast, salad lunch, grilled fish/dal dinner")

        if physical_activity == "No":
            exercise.append("You're not physically active — start slowly")
            exercise.append("Begin with 15 mins walking daily, increase gradually")
        else:
            exercise.append("Good that you're active — increase to 40-45 mins daily")

        if sleep_time < 6:
            exercise.append("Low sleep detected — poor sleep increases heart risk")
            exercise.append("Aim for 7-8 hours of sleep daily")

        exercise.append("Yoga and meditation for stress reduction")
        exercise.append("Avoid heavy exercise without doctor consultation")
        exercise.append("Best time: early morning exercise")
        exercise.append("Aim for 150 mins moderate activity per week (WHO)")

    else:
        diet.append("You're doing well — maintain a balanced healthy diet")

        if smoking == "Yes":
            diet.append("You smoke — quitting will significantly reduce future risk")
        if bmi > 25:
            diet.append(f"BMI {bmi:.1f} — consider reducing processed foods")
        else:
            diet.append("BMI is healthy — maintain current lifestyle")

        diet.append("Include lean proteins: eggs, fish, legumes")
        diet.append("Healthy fats: avocado, nuts, olive oil")
        diet.append("Stay hydrated — 8 glasses of water daily")
        diet.append("Snack on fruits, nuts, yogurt")

        exercise.append("30-45 mins moderate exercise 5 days a week")
        exercise.append("Mix cardio and strength training")
        exercise.append("Include yoga or meditation")

        if sleep_time < 7:
            exercise.append("Try to get 7-8 hours of sleep — important for heart health")

        exercise.append("Aim for 150 mins of moderate activity per week")

    return diet, exercise


def generate_pdf_report(details, prediction, probability, diet, exercise):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)

    c.setFont("Helvetica-Bold", 18)
    c.drawString(100, 750, "Heart Disease Risk Report")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, 720, "Patient Details:")
    c.setFont("Helvetica", 11)
    y = 700
    for key, val in details.items():
        c.drawString(100, y, f"{key}: {val}")
        y -= 18

    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, y - 10, f"Risk: {'HIGH RISK' if prediction == 1 else 'LOW RISK'} ({probability*100:.1f}%)")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, y - 40, "Diet Recommendations:")
    c.setFont("Helvetica", 10)
    y = y - 60
    for item in diet:
        c.drawString(110, y, f"- {item[:85]}")
        y -= 18
        if y < 100:
            c.showPage()
            y = 750

    c.setFont("Helvetica-Bold", 12)
    c.drawString(100, y - 10, "Exercise Recommendations:")
    c.setFont("Helvetica", 10)
    y -= 30
    for item in exercise:
        c.drawString(110, y, f"- {item[:85]}")
        y -= 18
        if y < 100:
            c.showPage()
            y = 750

    c.drawString(100, y - 20, "DISCLAIMER: For educational purposes only.")
    c.drawString(100, y - 38, "Please consult a qualified doctor for medical advice.")
    c.save()
    buffer.seek(0)
    return buffer