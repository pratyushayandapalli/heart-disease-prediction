from django import forms

# ── Clinical Mode choices ──────────────────────────────────
CHEST_PAIN_CHOICES = [
    ("ATA", "Atypical Angina"),
    ("NAP", "Non-Anginal Pain"),
    ("ASY", "Asymptomatic"),
    ("TA", "Typical Angina"),
]

RESTING_ECG_CHOICES = [
    ("Normal", "Normal"),
    ("ST", "ST"),
    ("LVH", "LVH"),
]

ST_SLOPE_CHOICES = [
    ("Up", "Up"),
    ("Flat", "Flat"),
    ("Down", "Down"),
]

YES_NO_CHOICES = [
    ("N", "No"),
    ("Y", "Yes"),
]

SEX_CHOICES = [
    ("M", "Male"),
    ("F", "Female"),
]


class ClinicalPredictionForm(forms.Form):
    age = forms.IntegerField(min_value=20, max_value=80, initial=50)
    sex = forms.ChoiceField(choices=SEX_CHOICES)
    chest_pain_type = forms.ChoiceField(choices=CHEST_PAIN_CHOICES, label="Chest Pain Type")
    resting_bp = forms.IntegerField(min_value=80, max_value=200, initial=120, label="Resting Blood Pressure (mmHg)")
    cholesterol = forms.IntegerField(min_value=100, max_value=600, initial=200, label="Cholesterol (mg/dl)")
    fasting_bs = forms.ChoiceField(choices=[(0, "No"), (1, "Yes")], label="Fasting Blood Sugar > 120mg/dl")
    resting_ecg = forms.ChoiceField(choices=RESTING_ECG_CHOICES, label="Resting ECG")
    max_hr = forms.IntegerField(min_value=60, max_value=220, initial=150, label="Max Heart Rate Achieved")
    exercise_angina = forms.ChoiceField(choices=YES_NO_CHOICES, label="Exercise Induced Angina")
    oldpeak = forms.FloatField(initial=1.0, label="Oldpeak (ST Depression)")
    st_slope = forms.ChoiceField(choices=ST_SLOPE_CHOICES, label="ST Slope")


# ── Public Mode choices ────────────────────────────────────
AGE_CATEGORY_CHOICES = [
    ("18-24", "18-24"), ("25-29", "25-29"), ("30-34", "30-34"),
    ("35-39", "35-39"), ("40-44", "40-44"), ("45-49", "45-49"),
    ("50-54", "50-54"), ("55-59", "55-59"), ("60-64", "60-64"),
    ("65-69", "65-69"), ("70-74", "70-74"), ("75-79", "75-79"),
    ("80 or older", "80 or older"),
]

SEX_PUB_CHOICES = [("Female", "Female"), ("Male", "Male")]

YESNO_CHOICES = [("No", "No"), ("Yes", "Yes")]

DIABETIC_CHOICES = [
    ("No", "No"),
    ("No, borderline diabetes", "No, borderline diabetes"),
    ("Yes", "Yes"),
    ("Yes (during pregnancy)", "Yes (during pregnancy)"),
]

PHYS_ACTIVITY_CHOICES = [("Yes", "Yes"), ("No", "No")]

GEN_HEALTH_CHOICES = [
    ("Excellent", "Excellent"), ("Very good", "Very good"),
    ("Good", "Good"), ("Fair", "Fair"), ("Poor", "Poor"),
]


class PublicPredictionForm(forms.Form):
    height = forms.IntegerField(min_value=100, max_value=250, initial=165, label="Height (cm)")
    weight = forms.IntegerField(min_value=30, max_value=200, initial=70, label="Weight (kg)")
    sex = forms.ChoiceField(choices=SEX_PUB_CHOICES, label="Sex")
    age_category = forms.ChoiceField(choices=AGE_CATEGORY_CHOICES, label="Age Category")
    smoking = forms.ChoiceField(choices=YESNO_CHOICES, label="Do you smoke?")
    alcohol = forms.ChoiceField(choices=YESNO_CHOICES, label="Do you drink alcohol regularly?")
    diabetic = forms.ChoiceField(choices=DIABETIC_CHOICES, label="Are you diabetic?")
    stroke = forms.ChoiceField(choices=YESNO_CHOICES, label="Have you ever had a stroke?")
    physical_activity = forms.ChoiceField(choices=PHYS_ACTIVITY_CHOICES, label="Are you physically active?")
    gen_health = forms.ChoiceField(choices=GEN_HEALTH_CHOICES, label="How is your general health?")
    sleep_time = forms.IntegerField(min_value=1, max_value=24, initial=7, label="Hours of sleep per night")
    physical_health = forms.IntegerField(min_value=0, max_value=30, initial=0, label="Days of poor physical health (last 30 days)")
    mental_health = forms.IntegerField(min_value=0, max_value=30, initial=0, label="Days of poor mental health (last 30 days)")
    diff_walking = forms.ChoiceField(choices=YESNO_CHOICES, label="Difficulty walking or climbing stairs?")