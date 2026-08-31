from django.shortcuts import render
from django.http import HttpResponse
from .forms import ClinicalPredictionForm, PublicPredictionForm
from .ml_utils import (
    predict_clinical, predict_public, generate_gauge_chart,
    get_recommendations_clinical, get_recommendations_public,
    generate_pdf_report
)


def clinical_predict(request):
    result = None
    chart = None
    diet = None
    exercise = None

    if request.method == "POST":
        form = ClinicalPredictionForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            prediction, probability = predict_clinical(data)
            chart = generate_gauge_chart(probability, prediction)
            diet, exercise = get_recommendations_clinical(
                data['age'], data['cholesterol'], data['resting_bp'],
                data['max_hr'], data['exercise_angina'], prediction
            )
            result = {
                "prediction": prediction,
                "probability": round(probability * 100, 1),
                "risk_label": "High Risk" if prediction == 1 else "Low Risk",
            }

            request.session['last_mode'] = 'clinical'
            request.session['last_data'] = data
            request.session['last_prediction'] = prediction
            request.session['last_probability'] = probability
            request.session['last_diet'] = diet
            request.session['last_exercise'] = exercise
    else:
        form = ClinicalPredictionForm()

    return render(request, "predictor/clinical_form.html", {
        "form": form,
        "result": result,
        "chart": chart,
        "diet": diet,
        "exercise": exercise,
    })


def public_predict(request):
    result = None
    chart = None
    diet = None
    exercise = None
    bmi = None

    if request.method == "POST":
        form = PublicPredictionForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            prediction, probability, bmi = predict_public(data)
            chart = generate_gauge_chart(probability, prediction)
            diet, exercise = get_recommendations_public(
                bmi, data['smoking'], data['physical_activity'],
                data['sleep_time'], data['diabetic'], prediction
            )
            result = {
                "prediction": prediction,
                "probability": round(probability * 100, 1),
                "risk_label": "High Risk" if prediction == 1 else "Low Risk",
                "bmi": round(bmi, 1),
            }

            request.session['last_mode'] = 'public'
            request.session['last_data'] = data
            request.session['last_prediction'] = prediction
            request.session['last_probability'] = probability
            request.session['last_diet'] = diet
            request.session['last_exercise'] = exercise
            request.session['last_bmi'] = bmi
    else:
        form = PublicPredictionForm()

    return render(request, "predictor/public_form.html", {
        "form": form,
        "result": result,
        "chart": chart,
        "diet": diet,
        "exercise": exercise,
    })


def download_pdf(request):
    mode = request.session.get('last_mode')
    data = request.session.get('last_data')
    prediction = request.session.get('last_prediction')
    probability = request.session.get('last_probability')
    diet = request.session.get('last_diet')
    exercise = request.session.get('last_exercise')

    if not data:
        return HttpResponse("No prediction found. Please make a prediction first.", status=400)

    if mode == 'public':
        bmi = request.session.get('last_bmi')
        details = {
            "BMI": f"{bmi:.1f}",
            "Age Category": data['age_category'],
            "Sex": data['sex'],
            "Smoking": data['smoking'],
            "Diabetic": data['diabetic'],
            "Physical Activity": data['physical_activity'],
        }
    else:
        details = {
            "Age": data['age'],
            "Sex": data['sex'],
            "Cholesterol": f"{data['cholesterol']} mg/dl",
            "Resting BP": f"{data['resting_bp']} mmHg",
            "Max HR": f"{data['max_hr']} bpm",
        }

    buffer = generate_pdf_report(details, prediction, probability, diet, exercise)

    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="heart_risk_report.pdf"'
    return response