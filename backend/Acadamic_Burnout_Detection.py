#!/usr/bin/env python
# coding: utf-8

# In[19]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


# In[18]:


#Loading the Dataset
df = pd.read_csv("synthetic_student_burnout_data.csv")
df.head()


# In[5]:


df.shape


# In[6]:


df.info()


# In[7]:


df.isnull().sum()


# In[8]:


df.describe()


# In[9]:


df["burnout_risk"].value_counts()


# In[10]:


df["burnout_risk"].value_counts(normalize=True)


# # Visualisations

# In[11]:


sns.lineplot(
    data=df,
    x="week",
    y="quiz_score",
    hue="burnout_risk",
    estimator="mean"
)

plt.title("Average Quiz Score Trend Over Time")
plt.xlabel("Week")
plt.ylabel("Quiz Score")
plt.legend(title="Burnout Risk (0=Normal, 1=At-Risk)")



# The plot shows a clear divergence in quiz score trends between normal and at-risk students. While normal students maintain stable performance throughout the semester, at-risk students exhibit a steady decline in average quiz scores, indicating that performance deterioration over time is a strong signal of academic burnout.

# In[12]:


sns.lineplot(
    data=df,
    x="week",
    y="avg_submission_delay",
    hue="burnout_risk",
    estimator="mean"
)

plt.title("Average Assignment Submission Delay Over Time")
plt.xlabel("Week")
plt.ylabel("Average Delay (Days)")
plt.legend(title="Burnout Risk (0=Normal, 1=At-Risk)")



# The average assignment submission delay for at-risk students increases steadily over time, while normal students maintain consistently low delays. This suggests that growing difficulty in meeting deadlines is a strong behavioral indicator of academic burnout.

# In[13]:


sns.lineplot(
    data=df,
    x="week",
    y="attendance_pct",
    hue="burnout_risk",
    estimator="mean"
)

plt.title("Average Attendance Trend Over Time")
plt.xlabel("Week")
plt.ylabel("Attendance Percentage")
plt.legend(title="Burnout Risk (0=Normal, 1=At-Risk)")



# The attendance trend shows a gradual decline for at-risk students, while normal students maintain consistently high attendance. This suggests reduced academic engagement over time among students experiencing burnout.

# # Feature Enginnering

# Raw weekly values capture isolated snapshots of student behavior but do not reflect how that behavior is changing over time. Trend-based and rolling features help capture the direction, momentum, and stability of academic behavior, which are critical for identifying gradual burnout patterns.

# In[14]:


df = df.sort_values(by=["student_id", "week"]).reset_index(drop=True)
df.head()


# In[19]:


df["quiz_avg_3w"] = (
    df.groupby("student_id")["quiz_score"]
      .transform(lambda x: x.rolling(window=3, min_periods=1).mean())
)

df[["student_id", "week", "quiz_score", "quiz_avg_3w"]].head(10)


# In[20]:


df["delay_avg_3w"] = (
    df.groupby("student_id")["avg_submission_delay"]
      .transform(lambda x: x.rolling(window=3, min_periods=1).mean())
)

df[["student_id", "week", "avg_submission_delay", "delay_avg_3w"]].head(10)


# In[21]:


df["attendance_avg_3w"] = (
    df.groupby("student_id")["attendance_pct"]
      .transform(lambda x: x.rolling(window=3, min_periods=1).mean())
)

df[["student_id", "week", "attendance_pct", "attendance_avg_3w"]].head(10)


# In[22]:


df["quiz_trend"] = (
    df.groupby("student_id")["quiz_score"]
      .diff()
      .fillna(0)
)

df[["student_id", "week", "quiz_score", "quiz_trend"]].head(10)


# In[23]:


df["attendance_trend"] = (
    df.groupby("student_id")["attendance_pct"]
      .diff()
      .fillna(0)
)

df[["student_id", "week", "attendance_pct", "attendance_trend"]].head(10)


# In[24]:


df["quiz_std_3w"] = (
    df.groupby("student_id")["quiz_score"]
      .transform(lambda x: x.rolling(window=3, min_periods=1).std())
      .fillna(0)
)

df[["student_id", "week", "quiz_score", "quiz_std_3w"]].head(10)


# In[25]:


feature_cols = [
    "quiz_avg_3w",
    "delay_avg_3w",
    "attendance_avg_3w",
    "quiz_trend",
    "attendance_trend",
    "quiz_std_3w",
    "study_sessions",
    "deadline_load"
]

X = df[feature_cols]
y = df["burnout_risk"]

X.head(), y.head()


# # Building Classification Model

# In[27]:


from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression


# In[28]:


X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)

X_train.shape, X_test.shape


# In[29]:


y_train.value_counts(normalize=True), y_test.value_counts(normalize=True)


# In[30]:


scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)


# In[31]:


log_reg = LogisticRegression(
    max_iter=1000,
    random_state=42
)

log_reg.fit(X_train_scaled, y_train)


# In[32]:


y_pred_lr = log_reg.predict(X_test_scaled)
y_prob_lr = log_reg.predict_proba(X_test_scaled)[:, 1]


# In[33]:


from sklearn.metrics import confusion_matrix

confusion_matrix(y_test, y_pred_lr)


# In[34]:


from sklearn.metrics import classification_report

print(classification_report(y_test, y_pred_lr))


# In[35]:


from sklearn.ensemble import RandomForestClassifier

rf_clf = RandomForestClassifier(
    n_estimators=200,
    random_state=42,
    class_weight="balanced"
)

rf_clf.fit(X_train, y_train)


# In[36]:


y_pred_rf = rf_clf.predict(X_test)
y_prob_rf = rf_clf.predict_proba(X_test)[:, 1]


# In[37]:


from sklearn.metrics import confusion_matrix

confusion_matrix(y_test, y_pred_rf)


# In[38]:


from sklearn.metrics import classification_report

print(classification_report(y_test, y_pred_rf))


# In[39]:


import pandas as pd

feature_importance = pd.DataFrame({
    "feature": feature_cols,
    "importance": rf_clf.feature_importances_
}).sort_values(by="importance", ascending=False)

feature_importance


# In[40]:


from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.metrics import recall_score, make_scorer

recall_scorer = make_scorer(recall_score, pos_label=1)

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

cv_recall = cross_val_score(
    rf_clf,
    X,
    y,
    cv=skf,
    scoring=recall_scorer
)

cv_recall, cv_recall.mean()


# # Building Regression Model

# Linear Regression was used as a baseline to predict next-week quiz scores. Model performance is evaluated using MAE and RMSE, which reflect average and large prediction errors respectively.

# In[43]:


df["quiz_score_next_week"] = (
    df.groupby("student_id")["quiz_score"].shift(-1)
)

df[["student_id", "week", "quiz_score", "quiz_score_next_week"]].head(12)


# In[44]:


reg_df = df.dropna(subset=["quiz_score_next_week"]).copy()

reg_df.shape


# In[45]:


y_reg = reg_df["quiz_score_next_week"]

reg_feature_cols = [
    "quiz_avg_3w",
    "delay_avg_3w",
    "attendance_avg_3w",
    "quiz_trend",
    "attendance_trend",
    "quiz_std_3w",
    "study_sessions",
    "deadline_load"
]

X_reg = reg_df[reg_feature_cols]


# In[46]:


X_reg.head(), y_reg.head()


# In[47]:


Xr_train, Xr_test, yr_train, yr_test = train_test_split( X_reg,y_reg,test_size=0.2,random_state=42)

Xr_train.shape, Xr_test.shape


# In[48]:


scaler_reg = StandardScaler()

Xr_train_scaled = scaler_reg.fit_transform(Xr_train)
Xr_test_scaled = scaler_reg.transform(Xr_test)


# In[49]:


from sklearn.linear_model import LinearRegression

lin_reg = LinearRegression()

lin_reg.fit(Xr_train_scaled, yr_train)


# In[50]:


y_pred_reg = lin_reg.predict(Xr_test_scaled)


# In[51]:


from sklearn.metrics import mean_absolute_error, mean_squared_error
import numpy as np

mae = mean_absolute_error(yr_test, y_pred_reg)
rmse = np.sqrt(mean_squared_error(yr_test, y_pred_reg))

mae, rmse


# The regression model predicts next-week quiz scores with an average error of around 4 marks, which provides a reasonable estimate of performance decline severity rather than exact score prediction.

# In[53]:


from sklearn.metrics import r2_score

r2_lr = r2_score(yr_test, y_pred_reg)
r2_lr


# In[54]:


from sklearn.ensemble import RandomForestRegressor

rf_reg = RandomForestRegressor(
    n_estimators=200,
    random_state=42
)

rf_reg.fit(Xr_train, yr_train)


# In[55]:


from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np

y_pred_rf_reg = rf_reg.predict(Xr_test)

mae_rf = mean_absolute_error(yr_test, y_pred_rf_reg)
rmse_rf = np.sqrt(mean_squared_error(yr_test, y_pred_rf_reg))
r2_rf = r2_score(yr_test, y_pred_rf_reg)

mae_rf, rmse_rf, r2_rf


# We evaluated both linear and non-linear regression models. Linear Regression achieved slightly lower prediction error, suggesting that short-term performance decline is largely linearly related to recent behavioral patterns.

# In[57]:


from sklearn.ensemble import RandomForestClassifier

rf_limited = RandomForestClassifier(
    n_estimators=100,
    max_depth=5,
    min_samples_leaf=10,
    random_state=42
)

rf_limited.fit(X_train, y_train)


# In[58]:


y_pred_limited = rf_limited.predict(X_test)
y_prob_limited = rf_limited.predict_proba(X_test)[:, 1]


# In[59]:


from sklearn.metrics import confusion_matrix

confusion_matrix(y_test, y_pred_limited)


# In[60]:


from sklearn.metrics import roc_auc_score

roc_auc_limited = roc_auc_score(y_test, y_prob_limited)
roc_auc_limited


# Even after constraining the Random Forest to shallow trees, the model maintains perfect ROC-AUC and zero false negatives. This indicates that the behavioral features are inherently discriminative, not overfitted

# # Using SHAP

# While the classification models demonstrate very strong predictive performance, accurate predictions alone are not sufficient for sensitive applications such as academic burnout detection. It is important to understand *why* a student is flagged as at risk, not just *that* they are flagged.
# 
# To address this, SHAP (SHapley Additive exPlanations) is used to interpret the Random Forest classifier. SHAP provides both global and local explanations by quantifying the contribution of each behavioral feature to the model’s predictions. This improves transparency, supports trust in the model, and enables actionable insights for early intervention.

# In[ ]:





# In[ ]:




# In[ ]:




# In[ ]:




# In[ ]:




# In[68]:


import numpy as np
import shap

np.__version__, shap.__version__


# In[69]:


# Build SHAP explainer for Random Forest classifier
explainer = shap.TreeExplainer(rf_clf)


# In[70]:


# Compute SHAP values for the test set
shap_values = explainer.shap_values(X_test)

# For binary classification, take SHAP values for class 1 (at-risk)
shap_values_at_risk = shap_values[1]


# In[71]:


# Global SHAP summary plot
shap.summary_plot(
    shap_values_at_risk,
    X_test,
    feature_names=feature_cols,
    show=False
)


# **Interpretation:**  
# The SHAP analysis confirms that behavioral consistency matters more than raw performance. Persistent assignment delays and irregular study effort are the strongest indicators of burnout risk, while stable attendance and steady academic performance act as protective factors.

# In[ ]:


 # Find first at-risk student in test set
at_risk_index = y_test[y_test == 1].index[0]

X_student = X_test.loc[[at_risk_index]]
X_student


# **Local Explanation:**  
# The model classified this student as at risk primarily due to persistent assignment delays, declining quiz performance, and reduced attendance over recent weeks. Although the workload remained moderate, behavioral disengagement and performance instability outweighed protective factors, indicating an early stage of academic burnout that may benefit from timely intervention.

# ## Risk Stratification
# 
# While the classification model predicts burnout risk as a binary outcome, prediction probabilities are further used to stratify students into Low, Medium, and High risk categories. This post-processing step improves interpretability and supports severity-aware intervention planning without modifying the underlying model.
# 

# In[76]:


def stratify_risk(burnout_probability):
    if burnout_probability < 0.30:
        return "Low Risk"
    elif burnout_probability < 0.60:
        return "Medium Risk"
    else:
        return "High Risk"


# In[77]:


# Get probability for one student
student_prob = rf_clf.predict_proba(X_student)[0][1]

risk_level = stratify_risk(student_prob)

student_prob, risk_level


# ## Intervention Recommendation Layer
# 
# After identifying burnout risk and stratifying severity levels, a rule-based intervention layer is applied to translate model insights into actionable academic support recommendations. This layer does not automate decisions; instead, it provides human-interpretable guidance based on dominant behavioral risk patterns.

# In[79]:


def recommend_interventions(student_row, risk_level):
    recommendations = []

    # High risk interventions
    if risk_level == "High Risk":
        if student_row["delay_avg_3w"] > 1.5:
            recommendations.append(
                "Time management support: assist with deadline planning and task prioritization."
            )
        if student_row["study_sessions"] < 3 or student_row["study_sessions"] > 6:
            recommendations.append(
                "Study routine stabilization: establish a consistent and balanced study schedule."
            )
        if student_row["attendance_avg_3w"] < 85 or student_row["attendance_trend"] < -3:
            recommendations.append(
                "Academic engagement support: recommend faculty or mentor check-in."
            )
        if student_row["quiz_avg_3w"] < 65 or student_row["quiz_trend"] < -5:
            recommendations.append(
                "Performance recovery support: provide subject-specific academic assistance."
            )

    # Medium risk interventions
    elif risk_level == "Medium Risk":
        recommendations.append(
            "Preventive guidance: monitor trends and encourage structured study habits."
        )

    # Low risk interventions
    else:
        recommendations.append(
            "Monitoring only: no immediate intervention required."
        )

    return recommendations


# In[80]:


# Example student (already selected earlier)
student_example = X_student

# Get probability and risk level
student_prob = rf_clf.predict_proba(student_example)[0][1]
risk_level = stratify_risk(student_prob)

# Get recommendations
recommendations = recommend_interventions(student_example.iloc[0], risk_level)

student_prob, risk_level, recommendations


# **Intervention Output:**  
# Based on the identified risk level and dominant behavioral patterns, the system suggests targeted academic support actions. These recommendations are advisory and intended to assist educators or mentors in planning timely, human-led interventions.

# In[82]:


import matplotlib.pyplot as plt

shap.summary_plot(
    shap_values_at_risk,
    X_test,
    feature_names=feature_cols,
    show=False
)

plt.tight_layout()
plt.savefig("shap_global_summary.png", dpi=300, bbox_inches="tight")



# In[ ]:





# In[ ]:





# In[94]:


X_student = X_test.iloc[[0]]
shap_values_student = explainer.shap_values(X_student)

shap.plots._waterfall.waterfall_legacy(
    explainer.expected_value[1],          # base value for class 1
    shap_values_student[1][0],             # SINGLE explanation vector
    feature_names=feature_cols,
    show=False
)

plt.savefig("shap_local_explanation.png", dpi=300, bbox_inches="tight")



# In[88]:


import pickle

with open("rf_clf.pkl", "wb") as f:
    pickle.dump(rf_clf, f)

with open("lin_reg.pkl", "wb") as f:
    pickle.dump(lin_reg, f)

with open("feature_cols.pkl", "wb") as f:
    pickle.dump(feature_cols, f)

with open("scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)

print("✅ Final deployment artifacts saved.")


# In[ ]:




