import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pprint


# Load dataset
df = pd.read_csv("powerconsumption.csv")

# Display the first five rows
print("="*50)
print("First Five Rows", "\n")
print(df.head(5), "\n")

# Display information about the dataset
print("="*50)
print("Information About Dataset", "\n")
print(df.info(), "\n")

# Describe the dataset
print("="*50)
print("Describe the Dataset", "\n")
print(df.describe(), "\n")

# Check for null values
print("="*50)
print("Null Values", "\n")
print(df.isnull().sum(), "\n")

# Fill missing values with mean for numerical columns
df['Temperature'].fillna(df['Temperature'].mean(), inplace=True)
df['Humidity'].fillna(df['Humidity'].mean(), inplace=True)
df['DiffuseFlows'].fillna(df['DiffuseFlows'].mean(), inplace=True)

# Check if there are still missing values
print(df.isnull().sum())

# Create new time-related columns
df["Datetime"] = pd.to_datetime(df["Datetime"])
df["Month"] = df["Datetime"].dt.month
df["Year"] = df["Datetime"].dt.year
df["Date"] = df["Datetime"].dt.date
df["Time"] = df["Datetime"].dt.time
df["Hour"] = df["Datetime"].dt.hour  # Extract hour from Datetime
df["Week"] = df["Datetime"].dt.isocalendar().week
df["Day"] = df["Datetime"].dt.day_name()

# Define seasons based on months
def month_to_season(month):
    if month in [12, 1, 2]:
        return 'Winter'
    elif month in [3, 4, 5]:
        return 'Spring'
    elif month in [6, 7, 8]:
        return 'Summer'
    elif month in [9, 10, 11]:
        return 'Autumn'

df['Season'] = df['Month'].apply(month_to_season)

# Set 'Datetime' as index
dataset = df.set_index("Datetime")
dataset.index = pd.to_datetime(dataset.index)

# Perform one-hot encoding on the 'Day' column
dataset = pd.get_dummies(dataset, columns=['Day'])

# Display the updated dataframe
print(dataset.head())

# Define features and target variable for machine learning model
X = dataset[['Temperature', 'Humidity', 'WindSpeed', 'GeneralDiffuseFlows', 'DiffuseFlows', 'Month',
        'Day_Friday', 'Day_Monday', 'Day_Saturday', 'Day_Sunday', 'Day_Thursday', 'Day_Tuesday', 'Day_Wednesday']]
y = dataset['PowerConsumption']

# Split data into training and test sets
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Standardize features
from sklearn.preprocessing import StandardScaler
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Initialize base models
from xgboost import XGBRegressor
from sklearn.ensemble import RandomForestRegressor

xgb_model = XGBRegressor(objective='reg:squarederror', random_state=42)
rf_model = RandomForestRegressor(random_state=42)

# Train base models
xgb_model.fit(X_train_scaled, y_train)
rf_model.fit(X_train_scaled, y_train)

# Make predictions on the test set
xgb_pred = xgb_model.predict(X_test_scaled)
rf_pred = rf_model.predict(X_test_scaled)

# Stack predictions
stacked_pred = np.column_stack((xgb_pred, rf_pred))

# Initialize meta-model (XGBoost)
meta_model = XGBRegressor(objective='reg:squarederror', random_state=42)

# Train meta-model on stacked predictions
meta_model.fit(stacked_pred, y_test)

# Make predictions on training set using meta-model
xgb_pred_train = xgb_model.predict(X_train_scaled)
rf_pred_train = rf_model.predict(X_train_scaled)
stacked_pred_train = np.column_stack((xgb_pred_train, rf_pred_train))
meta_pred_train = meta_model.predict(stacked_pred_train)

# Calculate R-squared on training set
from sklearn.metrics import r2_score
r2_train = r2_score(y_train, meta_pred_train)
print("R-squared on training set:", r2_train)

# Make predictions on test set using meta-model
meta_pred_test = meta_model.predict(stacked_pred)

# Calculate R-squared on test set
r2_test = r2_score(y_test, meta_pred_test)
print("R-squared on test set:", r2_test)

# Calculate RMSE, MSE, and MAE on test set
from sklearn.metrics import mean_squared_error, mean_absolute_error

rmse = np.sqrt(mean_squared_error(y_test, meta_pred_test))
print("Root Mean Squared Error (RMSE) on test set:", rmse)

mse = mean_squared_error(y_test, meta_pred_test)
print("Mean Squared Error (MSE) on test set:", mse)

mae = mean_absolute_error(y_test, meta_pred_test)
print("Mean Absolute Error (MAE) on test set:", mae)

# Plot actual vs. predicted values
plt.figure(figsize=(8, 6))
plt.scatter(y_test, meta_pred_test, color='blue', alpha=0.5)
plt.plot([min(y_test), max(y_test)], [min(y_test), max(y_test)], color='red', linestyle='--')
plt.title('Actual vs. Predicted Values')
plt.xlabel('Actual')
plt.ylabel('Predicted')
plt.show()

# Plot residuals
residuals = y_test - meta_pred_test
plt.figure(figsize=(8, 6))
plt.scatter(meta_pred_test, residuals, color='green', alpha=0.5)
plt.axhline(y=0, color='red', linestyle='--')
plt.title('Residual Plot')
plt.xlabel('Predicted Values')
plt.ylabel('Residuals')
plt.show()

# Predict power consumption for a given future date
from statsmodels.tsa.api import VAR

# Define features for the VAR model
var_features = ['Temperature', 'Humidity', 'WindSpeed', 'GeneralDiffuseFlows', 'DiffuseFlows']
var_data = dataset[var_features]

train_size = int(len(var_data) * 0.8)
var_train = var_data[:train_size]

# Train the VAR model
var_model = VAR(var_train)
var_model_fitted = var_model.fit(maxlags=15)

# Function to predict future values using VAR model
def predict_var(var_model_fitted, steps):
    lag_order = var_model_fitted.k_ar
    var_pred = var_model_fitted.forecast(var_data.values[-lag_order:], steps=steps)
    return var_pred

# Function to create static features for future dates
def create_static_features(future_dates):
    static_features_list = []
    for date in future_dates:
        month = date.month
        day_of_week = date.dayofweek
        static_features = [
            month,
            1 if day_of_week == 4 else 0,  # Friday
            1 if day_of_week == 0 else 0,  # Monday
            1 if day_of_week == 5 else 0,  # Saturday
            1 if day_of_week == 6 else 0,  # Sunday
            1 if day_of_week == 3 else 0,  # Thursday
            1 if day_of_week == 1 else 0,  # Tuesday
            1 if day_of_week == 2 else 0,  # Wednesday
        ]
        static_features_list.append(static_features)
    return pd.DataFrame(static_features_list, index=future_dates, columns=[
        'Month', 'Day_Friday', 'Day_Monday', 'Day_Saturday', 'Day_Sunday', 'Day_Thursday', 'Day_Tuesday', 'Day_Wednesday'
    ])

# Function to predict power consumption for a given date
def predict_power_consumption(date, var_model_fitted, scaler, xgb_model, rf_model, meta_model):
    future_date = pd.to_datetime(date)
    
    # Ensure the date is in the future
    if future_date <= dataset.index[-1]:
        raise ValueError("The date must be in the future.")
    
    # Calculate the number of steps to predict
    steps = (future_date - dataset.index[-1]).days
    
    # Predict future values using VAR
    var_forecast = predict_var(var_model_fitted, steps=steps)
    future_dates = pd.date_range(start=dataset.index[-1], periods=steps + 1, freq='D')[1:]
    
    # Create DataFrame for VAR predictions
    var_forecast_df = pd.DataFrame(var_forecast, index=future_dates, columns=var_features)
    
    # Create static features for future dates
    future_static_df = create_static_features(future_dates)
    
    # Combine VAR predictions and static features
    future_data = pd.concat([var_forecast_df, future_static_df], axis=1)
    
    # Standardize future data using the scaler fitted on the training data
    X_future_scaled = scaler.transform(future_data)
    
    # Predict power consumption using base models
    xgb_pred_future = xgb_model.predict(X_future_scaled)
    rf_pred_future = rf_model.predict(X_future_scaled)
    
    # Stack predictions
    stacked_pred_future = np.column_stack((xgb_pred_future, rf_pred_future))
    
    # Predict power consumption using meta-model
    meta_pred_future = meta_model.predict(stacked_pred_future)
    
    # Return the prediction for the requested date
    return meta_pred_future[-1]

# Take the date as input from the user
future_date = input("Enter the future date (YYYY-MM-DD): ")

# Predict power consumption for the input date
try:
    predicted_power_consumption = predict_power_consumption(future_date, var_model_fitted, scaler, xgb_model, rf_model, meta_model)
    print(f"Predicted power consumption for {future_date}: {predicted_power_consumption}")
except ValueError as e:
    print(e)

# Create a pivot table to analyze power consumption by season and hour
table = pd.pivot_table(df, values="PowerConsumption", columns="Season", index="Hour", aggfunc=np.mean)
print(table)
plt.figure(figsize=(14,12))
sns.heatmap(table, annot=True, fmt=".4f", linewidth=0.2)
plt.title('Heatmap of Power Consumption by Season and Hour')
plt.show()

# Plot hourly power consumption
plt.figure(figsize=(15,7))
hourly_yield = df.groupby(df['Hour'])[['PowerConsumption']].mean()
hourly_yield.plot(kind='bar', color='blue')
plt.title('Hourly Daily Electricity Consumption (kWh) Density')
plt.xlabel('Hour')
plt.ylabel('Average Electricity Consumption (kWh)')
plt.grid(True, axis='y')
plt.tight_layout()
plt.show()

# Calculate total power consumption for each date
daily_power = df.groupby(df['Datetime'].dt.date)['PowerConsumption'].sum().reset_index()

# Display the daily power consumption
print(daily_power)

# Plot the daily power consumption
plt.figure(figsize=(12, 6))
plt.plot(daily_power['Datetime'], daily_power['PowerConsumption'], marker='o', linestyle='-')
plt.title('Daily Power Consumption')
plt.xlabel('Date')
plt.ylabel('Total Power Consumption')
plt.grid(True)
plt.show()

# Extract day of the week from timestamp
df['DayOfWeek'] = df['Datetime'].dt.dayofweek

# Calculate total power consumption for each date
daily_power = df.groupby(df['Datetime'].dt.date)['PowerConsumption'].sum().reset_index()
daily_power["Day"] = pd.to_datetime(daily_power["Datetime"]).dt.day_name()

# Plot average power consumption by day of the week
plt.figure(figsize=(10, 6))
df.groupby('Day')['PowerConsumption'].mean().plot(kind='bar')
plt.title('Average Power Consumption by Day of the Week')
plt.xlabel('Day of the Week')
plt.ylabel('Average Power Consumption')
plt.xticks(rotation=45)
plt.grid(True)
plt.show()

# Aggregate power consumption data by month
monthly_power = df.groupby('Month')['PowerConsumption'].sum()

# Plot monthly power consumption
plt.figure(figsize=(10, 6))
plt.plot(monthly_power.index, monthly_power.values, marker='o', linestyle='-')
plt.title('Month vs. Average Power Consumption')
plt.xlabel('Month')
plt.ylabel('Average Power Consumption')
plt.xticks(range(1, 13))
plt.grid(True)
plt.show()
