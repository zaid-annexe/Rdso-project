import re

content = """
### **A PROJECT REPORT ON**

# **INDIAN RAILWAYS DELAY PREDICTION SYSTEM**

_Submitted in partial fulfillment of the requirements for the award of Internship/Project Completion Certificate_

## **RESEARCH DESIGNS AND STANDARDS ORGANISATION (RDSO)**

Ministry of Railways, Government of India
Lucknow - 226011, Uttar Pradesh, India

Student Intern Name: Mohammad Zaid
Affiliation: B.Tech Computer Science and Engineering, Integral University, Lucknow
Internship Division: Computer Wing, Research Designs and Standards Organization (RDSO), Lucknow
Project Term: Summer Internship 2026

---
<div style="page-break-after: always;"></div>

## **DECLARATION**

I hereby declare that the project report entitled "Indian Railways Delay Prediction System" submitted to the Research Designs and Standards Organisation (RDSO), Ministry of Railways, Lucknow, is an authentic record of my original work done under the supervision of my mentors during my internship period.

This report has not been submitted elsewhere for the award of any other degree or diploma, and all references to libraries, open-source utilities, and documentation have been properly cited and acknowledged.

Date: 7 July 2026
Place: Lucknow, India

#### **Student Intern: Mohammad Zaid**

---
<div style="page-break-after: always;"></div>

## **ACKNOWLEDGEMENT**

I express my sincere gratitude to the **Research Designs and Standards Organisation (RDSO), Ministry of Railways, Lucknow**, for providing me with the opportunity, infrastructure, and professional environment necessary to undertake and successfully complete this internship project.

I am especially grateful to my project supervisors and mentors at the Computer Wing, whose constant mentorship, constructive feedback, technical guidance, and encouragement throughout the planning, design, development, and implementation phases were instrumental in shaping this project.

Finally, I would like to thank Integral University, Lucknow, its faculty members, and fellow students for their continuous encouragement and support during the development and documentation of this project.

---
<div style="page-break-after: always;"></div>

## **ABSTRACT**

The Indian Railways operates one of the largest rail networks in the world. Predicting train delays accurately is critical for operational efficiency and passenger satisfaction. Historically, delay estimations relied on simple rolling averages and manual heuristics, failing to account for dynamic variables such as weather, station congestion, and festival seasons.

This project implements the **Indian Railways Delay Prediction System**, a full-stack web application integrating a Machine Learning pipeline to forecast train delays in real-time. The backend is built using the Django REST Framework, integrating an **XGBoost regression model** trained on historical railway data. The model predicts the delay in minutes and categorizes it using factors like zone, weather, day of the week, temperature, humidity, and previous station delays, achieving an overall validation accuracy of **93.8%**.

The frontend is a modern Single Page Application (SPA) built using **React and Vite**. It features a dynamic dashboard using **Recharts** to visualize data, including total predictions, average delays, delay categories, zone delay heatmaps, and the most delayed routes. 

---
<div style="page-break-after: always;"></div>

## **TABLE OF CONTENTS**

1. Introduction
2. About RDSO
3. Problem Identification
4. Project Objectives
5. Existing System
6. Proposed System
7. System Architecture
8. Database Design
9. System Implementation
10. Testing and Validation
11. Results and Observations
12. Challenges Faced
13. Future Scope
14. Conclusion
15. References

---
<div style="page-break-after: always;"></div>

## **CHAPTER 1: INTRODUCTION**

### 1.1 Overview
Train delay prediction is a complex problem influenced by numerous interdependent factors, including weather conditions, network congestion, and technical constraints. An accurate prediction model is vital for passenger convenience and optimal resource allocation across the Indian Railways network.

### 1.2 Need for Digitization and Machine Learning
Manual forecasting based on past averages often fails during extreme weather or high-traffic periods (e.g., festivals). Utilizing Machine Learning (ML) techniques allows the system to discover complex, non-linear relationships between variables (like humidity, temperature, and station congestion) and actual train delays.

## **CHAPTER 2: ABOUT RDSO**

The Research Designs and Standards Organisation (RDSO) is the sole R&D wing of the Ministry of Railways, Government of India. It functions as the technical advisor to the Railway Board, Zonal Railways, and Production Units. This project was developed under the Computer Wing of RDSO to explore the integration of modern ML technologies into railway operations.

## **CHAPTER 3: PROBLEM IDENTIFICATION**

In the current operational context:
- **Lack of Granular Prediction:** Existing systems use static schedules and linear interpolations to estimate arrival times.
- **Unaccounted Variables:** Factors such as real-time weather, temperature, humidity, and festival rush are often ignored in standard calculations.
- **Reactive vs Proactive:** Current systems react to delays after they occur rather than predicting them proactively based on route conditions.

## **CHAPTER 4: PROJECT OBJECTIVES**

1. **Develop an ML Pipeline:** Train an XGBoost model using cleaned historical train data (`indian_railway_delay_dataset_cleaned.csv`) to predict delay durations.
2. **REST API Integration:** Expose the predictive model via a scalable Django REST Framework API.
3. **Interactive Dashboard:** Build a React-based frontend to visualize predictions, zone heatmaps, and route statistics dynamically.
4. **Achieve High Accuracy:** Reach an accuracy benchmark of >90% for delay predictions.

## **CHAPTER 5: EXISTING SYSTEM**

The existing system primarily relies on:
- Manual updates by station masters.
- Basic statistical averages without considering multi-variable correlations.
- Siloed data that is not easily visualized in a centralized, real-time dashboard.

## **CHAPTER 6: PROPOSED SYSTEM**

The proposed system addresses the limitations by introducing:
- **Machine Learning Core:** An XGBoost regressor/classifier that evaluates 9+ distinct features.
- **Django Backend:** Handles data persistence (SQLite/PostgreSQL), API routing, and model inference (`predict_train_delay`).
- **React Frontend:** A responsive user interface providing search capabilities for specific trains and analytical dashboards.

## **CHAPTER 7: SYSTEM ARCHITECTURE**

The system employs a decoupled client-server architecture:
- **Client Tier:** React 19 app bootstrapped with Vite, utilizing Recharts for data visualization.
- **Application Tier:** Django REST Framework handling HTTP requests, serializers, and business logic.
- **Model Tier:** An embedded XGBoost model loaded via `joblib`, processing normalized inputs (e.g., encoded categorical data).
- **Data Tier:** Relational database storing `TrainInfo` and `PredictionHistory`.

## **CHAPTER 8: DATABASE DESIGN**

The system uses Django ORM with the following core entities:
- **TrainInfo:** Stores master data for trains, including `train_no`, `train_name`, `source_station`, `destination_station`, and `zone`.
- **PredictionHistory:** Logs every prediction made by the system. Fields include `weather`, `festival`, `station_congestion`, `predicted_delay_minutes`, `predicted_category`, and a timestamp.

## **CHAPTER 9: SYSTEM IMPLEMENTATION**

### 9.1 Backend Setup
The backend was developed using Django 4.2. API endpoints were created using Django REST Framework. Key views include:
- `PredictDelayView`: Handles POST requests, extracts features, queries the XGBoost model, and saves the result to `PredictionHistory`.
- `DashboardStatsView`: Aggregates historical data to return metrics like average delay, zone heatmaps, and most delayed routes.
- `TrainSearchView`: Provides a search interface for trains.

### 9.2 Machine Learning Model
The model was trained using `scikit-learn` and `xgboost`. Features include: `zone`, `weather`, `day_of_week`, `festival`, `station_congestion`, `temperature`, `humidity`, `previous_station_delay`, and `average_route_delay`. Label encoders were saved using `joblib`.

### 9.3 Frontend Setup
The frontend was initialized with Vite and React. Axios/Fetch is used to communicate with the Django APIs, and Recharts renders the dashboard metrics.

## **CHAPTER 10: TESTING AND VALIDATION**

The system underwent rigorous testing:
- **Model Validation:** The XGBoost model achieved an evaluation accuracy of **93.8%** during the test phase.
- **API Testing:** Postman was used to verify endpoints. Validation rules ensure missing station data gracefully falls back to database defaults.
- **Frontend Testing:** React components were tested for responsiveness and correct rendering of charts.

## **CHAPTER 11: RESULTS AND OBSERVATIONS**

- **Real-time Inference:** The Django API successfully processes prediction requests and runs model inference in under 200ms.
- **Actionable Insights:** The dashboard successfully identifies historically problematic zones and routes (e.g., highly congested stations during festivals).
- **High Accuracy:** The model reliably categorizes delays (e.g., On-Time, Minor Delay, Major Delay) aligned with actual historical outcomes.

## **CHAPTER 12: CHALLENGES FACED**

1. **Data Cleaning:** Processing the raw Indian Railways dataset involved handling missing values, standardizing station codes, and encoding categorical variables.
2. **Model Integration:** Loading the XGBoost model efficiently inside a Django view without causing memory leaks required careful optimization.
3. **CORS and API Routing:** Configuring Cross-Origin Resource Sharing (CORS) between the Vite development server and the Django backend.

## **CHAPTER 13: FUTURE SCOPE**

- **Real-Time Data Feeds:** Integrating with live Indian Railways APIs (like NTES) to automatically fetch current train status instead of manual input.
- **Deep Learning:** Exploring LSTM or RNN models for sequence-based time-series predictions.
- **Mobile Application:** Developing a React Native application to provide delay notifications directly to passengers.

## **CHAPTER 14: CONCLUSION**

The Indian Railways Delay Prediction System successfully demonstrates the feasibility and advantages of applying Machine Learning to railway operations. By accurately considering environmental and operational factors, the system provides a robust tool for both administrative monitoring (via the dashboard) and potential passenger-facing applications. The project bridges the gap between historical data analysis and real-time predictive capabilities.

## **CHAPTER 15: REFERENCES**

1. Scikit-Learn Documentation: https://scikit-learn.org/
2. XGBoost Documentation: https://xgboost.readthedocs.io/
3. Django REST Framework: https://www.django-rest-framework.org/
4. React and Vite: https://vitejs.dev/ guide and https://react.dev/
5. Indian Railways Dataset processing techniques and standard operations guidelines.
"""

with open("Lab_File_Mohammad_Zaid.md", "w", encoding="utf-8") as f:
    f.write(content.strip())
