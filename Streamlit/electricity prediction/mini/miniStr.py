import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from xgboost import XGBRegressor
from sklearn.ensemble import RandomForestRegressor
from statsmodels.tsa.api import VAR
from io import StringIO

# Function to load and preprocess data
def load_data(file):
    content = file.getvalue()
    if content:
        # Decode the bytes content to string using the appropriate encoding
        content_str = content.decode("utf-8")
        # Use StringIO to create a file-like object from the string content
        file_like_object = StringIO(content_str)
        df = pd.read_csv(file_like_object)
        # Preprocess the data as needed
        df['Temperature'].fillna(df['Temperature'].mean(), inplace=True)
        df['Humidity'].fillna(df['Humidity'].mean(), inplace=True)
        df['DiffuseFlows'].fillna(df['DiffuseFlows'].mean(), inplace=True)
        df["Datetime"] = pd.to_datetime(df["Datetime"])
        df["Month"] = df["Datetime"].dt.month
        df["Year"] = df["Datetime"].dt.year
        df["Date"] = df["Datetime"].dt.date
        df["Time"] = df["Datetime"].dt.time
        df["Hour"] = df["Datetime"].dt.hour  # Add this line to include the 'Hour' column
        df["Week"] = df["Datetime"].dt.isocalendar().week
        df["Day"] = df["Datetime"].dt.day_name()
        df['Season'] = df['Month'].apply(month_to_season)
        dataset = df.set_index("Datetime")
        dataset.index = pd.to_datetime(dataset.index)
        dataset = pd.get_dummies(dataset, columns=['Day'])
        return dataset
    else:
        return None



def month_to_season(month):
    if month in [12, 1, 2]:
        return 'Winter'
    elif month in [3, 4, 5]:
        return 'Spring'
    elif month in [6, 7, 8]:
        return 'Summer'
    elif month in [9, 10, 11]:
        return 'Autumn'

# Function to train models
def train_models(dataset):
    X = dataset[['Temperature', 'Humidity', 'WindSpeed', 'GeneralDiffuseFlows', 'DiffuseFlows', 'Month',
                 'Day_Friday', 'Day_Monday', 'Day_Saturday', 'Day_Sunday', 'Day_Thursday', 'Day_Tuesday', 'Day_Wednesday']]
    y = dataset['PowerConsumption']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    xgb_model = XGBRegressor(objective='reg:squarederror', random_state=42)
    rf_model = RandomForestRegressor(random_state=42)
    xgb_model.fit(X_train_scaled, y_train)
    rf_model.fit(X_train_scaled, y_train)
    xgb_pred = xgb_model.predict(X_test_scaled)
    rf_pred = rf_model.predict(X_test_scaled)
    stacked_pred = np.column_stack((xgb_pred, rf_pred))
    meta_model = XGBRegressor(objective='reg:squarederror', random_state=42)
    meta_model.fit(stacked_pred, y_test)
    return scaler, xgb_model, rf_model, meta_model, X_train_scaled, y_train, X_test_scaled, y_test

# Function to evaluate models
def evaluate_models(scaler, xgb_model, rf_model, meta_model, X_train_scaled, y_train, X_test_scaled, y_test):
    xgb_pred_train = xgb_model.predict(X_train_scaled)
    rf_pred_train = rf_model.predict(X_train_scaled)
    stacked_pred_train = np.column_stack((xgb_pred_train, rf_pred_train))
    meta_pred_train = meta_model.predict(stacked_pred_train)
    r2_train = r2_score(y_train, meta_pred_train)
    
    meta_pred_test = meta_model.predict(np.column_stack((xgb_model.predict(X_test_scaled), rf_model.predict(X_test_scaled))))
    r2_test = r2_score(y_test, meta_pred_test)
    rmse = np.sqrt(mean_squared_error(y_test, meta_pred_test))
    mse = mean_squared_error(y_test, meta_pred_test)
    mae = mean_absolute_error(y_test, meta_pred_test)

    return r2_train, r2_test, rmse, mse, mae, y_test, meta_pred_test

# Function to plot actual vs predicted values
def plot_actual_vs_predicted(y_test, meta_pred_test):
    plt.figure(figsize=(8, 6))
    plt.scatter(y_test, meta_pred_test, color='blue', alpha=0.5)
    plt.plot([min(y_test), max(y_test)], [min(y_test), max(y_test)], color='red', linestyle='--')
    plt.title('Actual vs. Predicted Values')
    plt.xlabel('Actual')
    plt.ylabel('Predicted')
    st.pyplot(plt)

# Function to plot residuals
def plot_residuals(y_test, meta_pred_test):
    residuals = y_test - meta_pred_test
    plt.figure(figsize=(8, 6))
    plt.scatter(meta_pred_test, residuals, color='green', alpha=0.5)
    plt.axhline(y=0, color='red', linestyle='--')
    plt.title('Residual Plot')
    plt.xlabel('Predicted Values')
    plt.ylabel('Residuals')
    st.pyplot(plt)

# Function to predict future power consumption
def predict_power_consumption(date, var_model_fitted, scaler, xgb_model, rf_model, meta_model, dataset, var_features):
    future_date = pd.to_datetime(date)
    if future_date <= dataset.index[-1]:
        raise ValueError("The date must be in the future.")
    steps = (future_date - dataset.index[-1]).days
    var_forecast = predict_var(var_model_fitted, steps=steps, var_data=dataset[var_features])
    future_dates = pd.date_range(start=dataset.index[-1], periods=steps + 1, freq='D')[1:]
    var_forecast_df = pd.DataFrame(var_forecast, index=future_dates, columns=var_features)
    future_static_df = create_static_features(future_dates)
    future_data = pd.concat([var_forecast_df, future_static_df], axis=1)
    X_future_scaled = scaler.transform(future_data)
    xgb_pred_future = xgb_model.predict(X_future_scaled)
    rf_pred_future = rf_model.predict(X_future_scaled)
    stacked_pred_future = np.column_stack((xgb_pred_future, rf_pred_future))
    meta_pred_future = meta_model.predict(stacked_pred_future)
    return meta_pred_future[-1]

def predict_var(var_model_fitted, steps, var_data):
    lag_order = var_model_fitted.k_ar
    var_pred = var_model_fitted.forecast(var_data.values[-lag_order:], steps=steps)
    return var_pred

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

def main():
    st.title("Power Consumption Forecasting")
    st.write("### Data Overview")
    
    data_file = st.file_uploader("Upload CSV", type=["csv"])
    
    if data_file:
        df = pd.read_csv(data_file)
        st.write("First five rows of the dataset:")
        st.write(df.head())
        
        
        buffer = df.info(buf=None)
        st.text(buffer)
        
        
        dataset = load_data(data_file)
        
        st.write("First five rows of the processed dataset:")
        st.write(dataset.head())
        
        st.write("Training models...")
        scaler, xgb_model, rf_model, meta_model, X_train_scaled, y_train, X_test_scaled, y_test = train_models(dataset)
        
        r2_train, r2_test, rmse, mse, mae, y_test, meta_pred_test = evaluate_models(scaler, xgb_model, rf_model, meta_model, X_train_scaled, y_train, X_test_scaled, y_test)
        
        st.write(f"R-squared on training set: {r2_train}")
        st.write(f"R-squared on test set: {r2_test}")
        st.write(f"Root Mean Squared Error (RMSE) on test set: {rmse}")
        st.write(f"Mean Squared Error (MSE) on test set: {mse}")
        st.write(f"Mean Absolute Error (MAE) on test set: {mae}")
        
        st.write("### Actual vs Predicted Values")
        plot_actual_vs_predicted(y_test, meta_pred_test)
        
        st.write("### Residual Plot")
        plot_residuals(y_test, meta_pred_test)
        
        st.write("### Future Power Consumption Prediction")
        future_date = st.text_input("Enter the future date (YYYY-MM-DD):")
        
        if future_date:
            var_features = ['Temperature', 'Humidity', 'WindSpeed', 'GeneralDiffuseFlows', 'DiffuseFlows']
            train_size = int(len(dataset[var_features]) * 0.8)
            var_train = dataset[var_features][:train_size]
            var_model = VAR(var_train)
            var_model_fitted = var_model.fit(maxlags=15)
            
            try:
                predicted_power_consumption = predict_power_consumption(future_date, var_model_fitted, scaler, xgb_model, rf_model, meta_model, dataset, var_features)
                st.write(f"Predicted power consumption for {future_date}: {predicted_power_consumption}")
            except ValueError as e:
                st.write(e)

        st.write("### Power Consumption Analysis")
        
        # Add debugging statements here to check the contents of the DataFrame df
        
        st.write("#### Heatmap of Power Consumption by Season and Hour")
        table = pd.pivot_table(df, values="PowerConsumption", columns="Season", index="Hour", aggfunc=np.mean)
        plt.figure(figsize=(14, 12))
        sns.heatmap(table, annot=True, fmt=".4f", linewidth=0.2)
        st.pyplot(plt)

        
        st.write("#### Hourly Power Consumption")
        plt.figure(figsize=(15, 7))
        hourly_yield = df.groupby(df['Hour'])[['PowerConsumption']].mean()
        hourly_yield.plot(kind='bar', color='blue')
        plt.title('Hourly Daily Electricity Consumption (kWh) Density')
        plt.xlabel('Hour')
        plt.ylabel('Average Electricity Consumption (kWh)')
        plt.grid(True, axis='y')
        plt.tight_layout()
        st.pyplot(plt)
        
        st.write("#### Daily Power Consumption")
        daily_power = df.groupby(df['Datetime'].dt.date)['PowerConsumption'].sum().reset_index()
        plt.figure(figsize=(12, 6))
        plt.plot(daily_power['Datetime'], daily_power['PowerConsumption'], marker='o', linestyle='-')
        plt.title('Daily Power Consumption')
        plt.xlabel('Date')
        plt.ylabel('Total Power Consumption')
        plt.grid(True)
        st.pyplot(plt)
        
        st.write("#### Average Power Consumption by Day of the Week")
        df['DayOfWeek'] = df['Datetime'].dt.dayofweek
        plt.figure(figsize=(10, 6))
        df.groupby('Day')['PowerConsumption'].mean().plot(kind='bar')
        plt.title('Average Power Consumption by Day of the Week')
        plt.xlabel('Day of the Week')
        plt.ylabel('Average Power Consumption')
        plt.xticks(rotation=45)
        plt.grid(True)
        st.pyplot(plt)
        
        st.write("#### Average Power Consumption by Month")
        df['Month'] = df['Datetime'].dt.month
        monthly_power = df.groupby('Month')['PowerConsumption'].sum()
        plt.figure(figsize=(10, 6))
        plt.plot(monthly_power.index, monthly_power.values, marker='o', linestyle='-')
        plt.title('Month vs. Average Power Consumption')
        plt.xlabel('Month')
        plt.ylabel('Average Power Consumption')
        plt.xticks(range(1, 13))
        plt.grid(True)
        st.pyplot(plt)

if __name__ == "__main__":
    main()
