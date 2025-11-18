from flask import Flask, render_template, request, jsonify
import yfinance as yf
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
import json

app = Flask(__name__)

def fetch_stock_data(symbol, start_date):
    stock_data = yf.download(symbol, start=start_date, end=pd.Timestamp.now())
    return stock_data

def preprocess_data(stock_data):
    stock_data['Price_Up'] = np.where(stock_data['Close'].shift(-1) > stock_data['Close'], 1, 0)
    stock_data.dropna(inplace=True)
    X = stock_data[['Open', 'High', 'Low', 'Close', 'Volume']]
    y = stock_data['Price_Up']
    return X, y

def train_model(X, y):
    model = LogisticRegression()
    model.fit(X, y)
    return model

def predict_future_price(model, last_data_point, days=5):  # Predict 5 days by default
    predictions = []
    for _ in range(days):
        prediction = model.predict(last_data_point)
        predictions.append(prediction[0])  # No need to flip the predictions
        last_data_point = np.roll(last_data_point, -1)
        last_data_point[-1][-1] = prediction[0]
    return predictions


@app.route('/')
def index():
    return render_template('pp.html')

@app.route('/predict', methods=['POST'])
def predict():
    symbol = request.form['symbol']
    start_date = request.form['start_date']
    print("Symbol:", symbol)
    print("Start Date:", start_date)
    
    stock_data = fetch_stock_data(symbol, start_date)
    X, y = preprocess_data(stock_data)
    model = train_model(X, y)

    last_data_point = X[-1:].values.reshape(1, -1)
    predictions = predict_future_price(model, last_data_point)

    # Convert predictions to 'Up' or 'Down'
    converted_predictions = ['Up' if pred == 1 else 'Down' for pred in predictions]
    print("Predictions:", converted_predictions)

    # Convert stock data to JSON format
    stock_data_json = stock_data.to_json(orient='index')

    # jsonify the predictions and stock data
    return jsonify({'predictions': converted_predictions, 'stock_data': json.loads(stock_data_json)})


if __name__ == '__main__':
    app.run(debug=True)
