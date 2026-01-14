from sqlalchemy.engine import create_engine
import pyodbc
import pandas as pd
import os
from dotenv import load_dotenv
import datetime
import numpy as np
import seaborn as sb
import matplotlib.pyplot as plt
import gradio as gr
import itertools
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from catboost import CatBoostRegressor, Pool 

DATABASE_NAME = ["ScrapedColleges", "TestArea"]
#Change index to 1 when testing output to a database.
index = 1
SERVER = "WILBUR"
DATABASE = DATABASE_NAME[index]
engine = create_engine('mssql+pyodbc://@' + SERVER + '/' + DATABASE +
                           '?trusted_connection=yes&driver=ODBC+Driver+17+for+SQL+Server')


# General Query
query = '''
WITH a AS (
    SELECT 
        ROW_NUMBER() OVER (PARTITION BY SECTION_NAME, TERM ORDER BY ENROLLMENTS DESC) as rn,
        *
    FROM cabtest
    WHERE SECTION_NAME <> 'MATH-502-01' AND SECTION_NAME <> 'ESL-502-01' 
    AND SECTION_NAME <> 'ENGL-502-01' AND SECTION_NAME <> 'CABT-502-01'
    AND M1_CLASSLOCATIONS <> 'Online Course' AND M1_CLASSTIMESTART IS NOT NULL
    AND M1_CLASSTIMEEND IS NOT NULL AND M1_DAYSOFTHEWEEK IS NOT NULL
    AND MODALITY1 <> 'No Required Times Online Lect' AND MODALITY1 <> 'Independent Study'
)
SELECT *
FROM a
WHERE rn = 1
ORDER BY ENROLLMENTS DESC;
'''

df = pd.read_sql(query, engine)

# Function that converts class times to numerical values
def process_times(df):
    df = df.copy()

    # Convert time strings into datetime objects. Invalid objects changed to NaT
    df['START_DT'] = pd.to_datetime(df['M1_CLASSTIMESTART'], format="%I:%M %p", errors='coerce')
    df['END_DT'] = pd.to_datetime(df['M1_CLASSTIMEEND'], format="%I:%M %p", errors='coerce')

    # Convert datetime to numeric hours (9:30 -> 9.5)
    df['START_TIME'] = df['START_DT'].dt.hour + df['START_DT'].dt.minute / 60
    df['END_TIME'] = df['END_DT'].dt.hour + df['END_DT'].dt.minute / 60
    return df


# Training model which predicts expected course enrollments based on schedule
def train_model(df_clean, target='ENROLLMENTS', imp_cols=None, cat_features=None):
    df = process_times(df_clean.copy())

    if imp_cols is None:
        imp_cols = ['START_TIME', 'END_TIME', 'M1_DAYSOFTHEWEEK', 
        'MODALITY1', 'CAPACITY', 'AVAIL_SEATS', 'M1_INSTRUCTOR', 'SUBJECT']
        
    if cat_features is None:
        cat_features = ['M1_DAYSOFTHEWEEK', 'MODALITY1', 'M1_INSTRUCTOR', 'SUBJECT']

    x = df[imp_cols]
    y = df[target]

    # Splitting into training and testing sets
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)

    # Initialize regressor
    model = CatBoostRegressor(
        iterations = 1000, # boosting iterations
        depth = 9, # tree depth 
        learning_rate = 0.05, # avoid overfitting 
        loss_function = 'RMSE',
        verbose = 100
    )
    
    # Train model
    model.fit(
        x_train, y_train,
        eval_set = (x_test, y_test),
        cat_features = cat_features,
        use_best_model = True # selecting best iteration based on eval-set
    )

    return model, imp_cols, cat_features, x_test, y_test


# Prediction function
def predict_enrollment(model, start_time, end_time, days_of_week, 
                       modality, capacity, avail_seats, instructor, subject):
    
    # Make sure all inputs are lists
    if not isinstance(start_time, list): start_time = [start_time]
    if not isinstance(end_time, list): end_time = [end_time]
    if not isinstance(days_of_week, list): days_of_week = [days_of_week]
    if not isinstance(modality, list): modality = [modality]
    if not isinstance(capacity, list): capacity = [capacity]
    if not isinstance(avail_seats, list): avail_seats = [avail_seats]
    if not isinstance(instructor, list): instructor = [instructor]
    if not isinstance(subject, list): subject = [subject]

    # Generate all combinations
    combos = list(itertools.product(start_time, end_time, days_of_week, 
                                    modality, capacity, avail_seats, instructor, subject))

    df_pred = pd.DataFrame(combos, columns=[
        "START_TIME", "END_TIME", "M1_DAYSOFTHEWEEK", 
        "MODALITY1", "CAPACITY", "AVAIL_SEATS", "M1_INSTRUCTOR", "SUBJECT"
    ])

    # Predict enrollments
    df_pred["Predicted_Enrollments"] = model.predict(df_pred)
    return df_pred


# Gradio GUI function 
def predict_enrollment_gui(start_time, end_time, days_of_week, modality, capacity, avail_seats, instructor, subject):
    # Convert time to decimal 
    start_time = time_to_decimal(start_time)
    end_time = time_to_decimal(end_time)

    # Reorder days
    standard_order = ["M", "T", "W", "Th", "F"]
    #days_of_week = [day for day in standard_order if day in days_of_week]
    days_of_week = "/".join(days_of_week) # combine selected days
    days_of_week = days_of_week.upper()

    # Normalize text inputs
    days_of_week = days_of_week.strip().upper()
    modality = modality.strip().title()
    instructor = instructor.strip().title()
    subject = subject.strip().upper()
    
    # Create dataframe for model (single row)
    df_pred = pd.DataFrame({
        "START_TIME": [start_time],
        "END_TIME": [end_time],
        "M1_DAYSOFTHEWEEK": [days_of_week],
        "MODALITY1": [modality],
        "CAPACITY": [capacity],
        "AVAIL_SEATS": [avail_seats],
        "M1_INSTRUCTOR": [instructor],
        "SUBJECT": [subject]
    })
    prediction = model.predict(df_pred)[0] 
    return round(prediction, 2)


# Converting string to decimal function
def time_to_decimal(time_str):
    dt = pd.to_datetime(time_str, format="%I:%M %p", errors='coerce')
    if pd.isna(dt):
        raise ValueError(f"Invalid time format: {time_str}")
    return dt.hour + dt.minute / 60 # converting to decimal hours

# Extract subject code from section name ("MATH-6-SEC01" -> "MATH")
df = df.copy()
df['SUBJECT'] = df['SECTION_NAME'].str.extract(r'([A-Z]+)')[0]

target = 'ENROLLMENTS'
imp_cols = ['START_TIME', 'END_TIME', 'M1_DAYSOFTHEWEEK',
            'MODALITY1', 'CAPACITY', 'AVAIL_SEATS', 'M1_INSTRUCTOR']

df_clean = process_times(df.copy())

# Replace missing values 
for col in imp_cols:
    if df_clean[col].dtype == 'object': # replacing objects with 'Unknown'
        df_clean[col] = df_clean[col].fillna("Unknown")
    else:
        df_clean[col] = df_clean[col].fillna(df_clean[col].mean()) # replacing numeric NaNs with mean

df_clean = df_clean.dropna(subset=["START_TIME", "END_TIME"])
df_clean.dropna(subset=[target], inplace=True) # dropping any rows where values missing

# Load or train model
model = CatBoostRegressor()
model.load_model("catboost_enrollment_m1.cbm")


# Code that runs when testingModel is executed
if __name__ == "__main__":
    # Uncomment if you need to retrain 
    #model, imp_cols_used, cat_features_used, x_test, y_test = train_model(df_clean, target='ENROLLMENTS')

    # Making predictions on test set
    # y_pred = model.predict(x_test)

    # Info about the model 
    # y_pred = model.predict(x_test)
    # mse = mean_squared_error(y_test, y_pred)
    # rmse = mse ** 0.5
    # mae = mean_absolute_error(y_test, y_pred)
    # r2 = r2_score(y_test, y_pred)

    # print(f"RMSE: {rmse}") # diff between predicted and actual vals
    # print(f"MAE: {mae}") # average absolute difference
    # print(f"R^2: {r2}") # variance explained by model 

    # Plotting predicted vs actual enrollments
    # plt.scatter(y_test, y_pred, alpha=0.6)
    # plt.xlabel("Actual Enrollments")
    # plt.ylabel("Predicted Enrollments")
    # plt.title("Predicted vs Actual Enrollments")
    # plt.plot([y_test.min(),y_test.max()], [y_test.min(), y_test.max()], 'r--')
    # plt.show()

    # results_df = x_test.copy()
    # results_df['SECTION_NAME'] = df_clean.loc[x_test.index, 'SECTION_NAME']
    # results_df['M1_INSTRUCTOR'] = df_clean.loc[x_test.index, 'M1_INSTRUCTOR']

    # results_df['Actual'] = y_test.values
    # results_df['Predicted'] = y_pred
    # results_df['Error'] = abs(results_df['Actual'] - results_df['Predicted'])

    # # Identify courses where model was least accurate 
    # worst_predictions = results_df.sort_values(by='Error', ascending=False)
    # print(worst_predictions[['SECTION_NAME', 'M1_INSTRUCTOR', 'Actual', 'Predicted', 'Error']].head(10))
    df_clean.head(1200).to_csv("new_query.csv", index=False)
    print("Query results saved to new_query.csv")

    # Create Gradio interface 
    inputs = [
        gr.Textbox(label="Start Time (e.x. 9:30 AM)"),
        gr.Textbox(label="End Time (e.x. 12:00 PM)"),
        gr.CheckboxGroup(["M", "T", "W", "Th", "F"], label="Days of the Week"),
        gr.Dropdown(["In-Person", "Hybrid"], label="Modality"),
        gr.Number(label="Capacity"),
        gr.Number(label="Available Seats"),
        gr.Textbox(label="Instructor"),
        gr.Textbox(label="Subject Code")
    ]
    output = gr.Number(label="Predicted Enrollments")

    app = gr.Interface(
        fn=predict_enrollment_gui,
        inputs=inputs,
        outputs=output,
        title="Course Enrollment Predictor",
        description="Enter course details to predict expected enrollments."
    )

    app.launch()

    #Predict enrollment without running app 
    print(model.get_feature_importance(prettified=True))
    predicted = predict_enrollment(
        model,
        start_time= 12.00,
        end_time= 13.00,
        days_of_week="M/T/W/Th",
        modality="Required Times on Campus Lect",
        capacity=34,
        avail_seats=8,
        instructor="martin e. garcia",
        subject="engl"
    )

    best_schedule = predicted.loc[predicted['Predicted_Enrollments'].idxmax()]
    print(best_schedule)


# Predict best times to schedule classes (depending on highest enrollment number)
# def find_best_times(df, subject_col='SUBJECT', time_col='START_TIME', pred_col='Predicted', n=3):
# think about excluding classes where enrollment = 0 