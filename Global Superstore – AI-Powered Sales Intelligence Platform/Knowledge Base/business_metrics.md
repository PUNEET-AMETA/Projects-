

\# Global Superstore - Business Metrics Documentation



\## 1. Revenue Metrics



\### Total Revenue

Definition: Total sales generated from all transaction rows.



SQL:

SELECT SUM(sales) AS total\_revenue

FROM orders;



\### Average Order Value (AOV)

Definition: Average revenue generated per unique order.



SQL:

SELECT

&#x20;   SUM(sales) / COUNT(DISTINCT order\_id) AS average\_order\_value

FROM orders;



\## 2. Profit Metrics



\### Total Profit

Definition: Total profit generated from all transactions.



SQL:

SELECT SUM(profit) AS total\_profit

FROM orders;



\### Profit Margin

Definition: Percentage of revenue retained as profit.



Formula:

(Total Profit / Total Revenue) \* 100



SQL:

SELECT

&#x20;   (SUM(profit) / NULLIF(SUM(sales), 0)) \* 100

&#x20;   AS profit\_margin

FROM orders;



\## 3. Customer Metrics



\### Total Customers

Definition: Number of unique customers.



SQL:

SELECT COUNT(DISTINCT customer\_id)

FROM orders;



\### Repeat Customers

Definition: Customers who placed more than one unique order.



SQL:

SELECT COUNT(\*) AS repeat\_customers

FROM (

&#x20;   SELECT customer\_id

&#x20;   FROM orders

&#x20;   GROUP BY customer\_id

&#x20;   HAVING COUNT(DISTINCT order\_id) > 1

) AS customer\_orders;



\### Repeat Customer Rate

Formula:

(Repeat Customers / Total Customers) \* 100



\## 4. Order Metrics



\### Total Orders

Definition: Number of unique orders.



SQL:

SELECT COUNT(DISTINCT order\_id)

FROM orders;



\### Total Quantity Sold

SQL:

SELECT SUM(quantity)

FROM orders;



\### Average Discount

SQL:

SELECT AVG(discount)

FROM orders;



\## 5. Time-Based Analysis



\### Monthly Revenue

SQL:

SELECT

&#x20;   DATE\_FORMAT(order\_date, '%Y-%m') AS month,

&#x20;   SUM(sales) AS revenue

FROM orders

GROUP BY DATE\_FORMAT(order\_date, '%Y-%m')

ORDER BY month;



\### Yearly Revenue

SQL:

SELECT

&#x20;   YEAR(order\_date) AS year,

&#x20;   SUM(sales) AS revenue

FROM orders

GROUP BY YEAR(order\_date)

ORDER BY year;



\### Year-over-Year Revenue Growth

Formula:

((Current Year Revenue - Previous Year Revenue)

&#x20;/ Previous Year Revenue) \* 100



\## 6. Forecasting Metrics



\### MAE

Mean Absolute Error.

Measures the average absolute difference between actual

and predicted revenue.

Lower is better.



\### RMSE

Root Mean Squared Error.

Penalizes larger forecasting errors more heavily.

Lower is better.



\### MAPE

Mean Absolute Percentage Error.

Measures average absolute percentage forecasting error.

Lower is better.



Formula:

Mean(|(Actual - Predicted) / Actual|) \* 100



\## 7. Model Comparison Results



Forecasting period:

January 2014 to December 2014.



Models evaluated:

\- Seasonal Naive

\- Random Forest

\- XGBoost

\- SARIMA



Results:



| Model | MAE | RMSE | MAPE |

|---|---:|---:|---:|

| Seasonal Naive | 74509.97 | 90875.61 | 19.44 |

| Random Forest | 68747.53 | 82075.66 | 17.56 |

| XGBoost | 68431.16 | 80145.64 | 18.42 |

| SARIMA | 40765.92 | 56071.18 | 9.51 |



Best model: SARIMA



Reason:

SARIMA achieved the lowest MAE, RMSE and MAPE

on the 2014 holdout period.



Important:

The 2015 forecast is a historical demonstration forecast,

not a prediction of current business performance.



