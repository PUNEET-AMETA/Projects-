

\# Forecasting Documentation – Global Superstore



\## 1. Objective



The objective of forecasting is to predict future monthly sales revenue using historical Global Superstore data.



The forecasting pipeline compares multiple statistical and machine learning models to identify the most accurate approach.



\## 2. Dataset



\- Source: Global Superstore dataset

\- Historical period: January 2011 to December 2014

\- Total transaction rows: 51,290

\- Monthly observations: 48

\- Target variable: Monthly revenue

\- Revenue column: sales

\- Forecast frequency: Monthly



\## 3. Training and Testing Strategy



The dataset was divided chronologically to avoid data leakage.



\- Training period for Seasonal Naive and SARIMA: January 2011 – December 2013

\- Testing period: January 2014 – December 2014

\- Testing observations: 12 months



For Random Forest and XGBoost, lag-based features were created using the previous 12 months of revenue.



Therefore, the supervised ML training dataset contains 24 observations after creating the lag features.



The models forecast the 12 months of 2014 recursively.



\## 4. Models Compared



\### Seasonal Naive



Uses revenue from the corresponding month of the previous year as the forecast.



For example, January 2014 is forecast using January 2013 revenue.



\### Random Forest



An ensemble machine learning model that uses multiple decision trees.



Lag features from previous months are used to predict future revenue.



\### XGBoost



A gradient boosting model that builds decision trees sequentially to reduce prediction errors.



It uses historical monthly revenue lag features.



\### SARIMA



Seasonal Autoregressive Integrated Moving Average.



SARIMA captures trend, autoregressive patterns, differencing, and seasonality in time-series data.



It was evaluated on the 2014 holdout period and subsequently refitted using all 48 historical observations to forecast 2015.



\## 5. Evaluation Metrics



\### MAE – Mean Absolute Error



Measures the average absolute difference between actual and predicted revenue.



Lower MAE indicates better forecasting accuracy.



\### RMSE – Root Mean Squared Error



Measures the square root of average squared prediction errors.



It penalizes larger errors more heavily.



Lower RMSE indicates better performance.



\### MAPE – Mean Absolute Percentage Error



Measures the average absolute percentage error between actual and predicted revenue.



Lower MAPE indicates better percentage-based forecasting accuracy.



\## 6. Model Comparison Results



The following results were obtained on the 2014 testing period.



| Model | MAE | RMSE | MAPE |

|---|---:|---:|---:|

| Seasonal Naive | 74,509.97 | 90,875.61 | 19.44% |

| Random Forest | 68,747.53 | 82,075.66 | 17.56% |

| XGBoost | 68,431.16 | 80,145.64 | 18.42% |

| SARIMA | 40,765.92 | 56,071.18 | 9.51% |



\## 7. Best Performing Model



SARIMA performed best among the four evaluated models.



\- MAE: 40,765.92

\- RMSE: 56,071.18

\- MAPE: 9.51%



It achieved the lowest error across all three evaluation metrics.



SARIMA is therefore the selected model for the historical forecasting demonstration.



\## 8. Future Revenue Forecast



After model comparison, SARIMA was refitted using all 48 monthly observations from January 2011 to December 2014.



The refitted model generated monthly revenue forecasts for January 2015 to December 2015.



These forecasts are stored in:



sarima\_future\_forecast\_2015.csv



The forecast results are available in the Power BI Predictive Analytics report.



\## 9. Important Limitations



\- The dataset contains only 48 monthly observations.

\- The models were evaluated on historical data from 2014.

\- The 2015 forecasts are historical demonstration forecasts, not current business forecasts.

\- Future market conditions may differ from historical patterns.

\- Model performance may change when new data becomes available.

\- The recursive forecasting approach can accumulate prediction errors over time.

\- The reported evaluation metrics apply to the 2014 holdout period.



\## 10. Business Applications



Revenue forecasting can help businesses:



\- Plan inventory and stock requirements.

\- Estimate future sales revenue.

\- Support budgeting and financial planning.

\- Identify expected revenue patterns.

\- Support operational and strategic decisions.



\## 11. Recommended Interpretation



SARIMA was the best-performing model on the historical 2014 test period.



Its results demonstrate the value of seasonal time-series forecasting for this dataset. However, the model should be retrained and reevaluated using newer data before being used for real-world business decisions.



