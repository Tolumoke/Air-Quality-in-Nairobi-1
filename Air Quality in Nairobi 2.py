import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import pytz
from pymongo import MongoClient
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

          # PREPARE DATA

  # IMPORT

# Connecting to database
client = MongoClient(host="localhost", port=27017)
db  = client["air-quality"]
nairobi = db["nairobi"]

# Creating a wrangle function to clean the data
def wrangle(collection):
  results = collection.find(
      {
          "metadata.site": 29,
          "metadata.measurement": "P2"
      },
      projection = {"P2": 1, "timestamp": 1, "_id": 0}
  )                                                                     # accessing the collection to specify which metadata site and reading to prepare for ML operations
  df = pd.DataFrame(results).set_index("timestamp")                     # To set the dictionary ("result") into pandas to be read in DataFrame format

  df.index = df.index.tz_localize("UTC").tz_convert("Africa/Nairobi")   # To localize and convert the timezone to Nairobi timezone

  df = df[df["P2"] < 500]                                               # To remove outliers

  df = df.resample("1H").mean().fillna(method=ffill).to_frame()         # Set the timestamp to 1 hr intervals for more effective PM 2.5 reading, and forward fill the NaN created in the process
                                                                        # and set the result back to dataframe
  df["P2.L1"] = df["P2"].shift(1)                                       # Create a new feature P2.L1 from the target P2 by lagging the timestamp by 1hr

  df.dropna(inplace=True)                                               # Drop the NaN created in the process

  return df


df = wrangle(nairobi)
df.shape
df.head()

# EXPLORE

# Creating a box plot for PM 2.5 reading
fig, ax = plt.subplots(figsize=(15, 6))

df["P2"].plot(kind="box", title="Distribution of PM2.5 Readings", vert=False, ax=ax)

# Creating a line plot for PM 2.5 reading
fig, ax = plt.subplots(figsize=(15, 6))

df["P2"].plot(kind="line", xlabel="Time", ylabel="PM2.5", title="PM2.5 Time Series", ax=ax)

# Note: You don't have to include the 'kind="line"' statement.
# Pandas will automatically find out it's a line plot if no argument is passed.

# Plotting the rolling average of PM 2.5 reading
fig, ax = plt.subplots(figsize=(15, 6))

df["P2"].rolling(168).mean().plot(xlabel="Timestamp", ylabel="PM2.5", title="Weekly Rolling Average", ax=ax);

# AUTOCORRELATION: Correlation between PM 2.5 reading and itself by an hour lag
fig, ax = plt.subplots(figsize=(6, 6))

ax.scatter(x=df["P2.L1"], y=df["P2"]),
ax.plot([0, 120], [0, 120], linestyle="--", color="orange")
plt.xlabel("P2.L1"),
plt.ylabel("P2"),
plt.title("PM 2.5 Autocorrelation");

        # SPLIT
# Vertical Split
target = "P2"
y = df[target]
X = df.drop(columns=target)
y.head()

# Train-Test Split for TIME SERIES (Horizontal Split)
cutoff = int(len(y) * 0.8)

X_train, y_train = X.iloc[:cutoff], y.iloc[:cutoff]
X_test, y_test = X.iloc[cutoff:], y.iloc[cutoff:]


          # BUILD MODEL
# BASELINE
# Calculating the baseline mae for the model
y_pred_baseline = [y_train.mean()] * len(y_train)
mae_baseline = mean_absolute_error(y_pred_baseline, y_train)

print("Mean P2 Reading:", round(y_train.mean(), 2))
print("Baseline MAE:", round(mae_baseline, 2))

# ITERATE
# Instantiating a LinearRegression model, and fitting it to the training data created above.
model = LinearRegression()
model.fit(X_train, y_train)

# EVALUATE
# Calculate the training and test mean absolute error for your model.
training_mae = mean_absolute_error(y_train, model.predict(X_train))
test_mae = mean_absolute_error(y_test, model.predict(X_test))
print("Training MAE:", round(training_mae, 2))
print("Test MAE:", round(test_mae, 2))

# COMMUNICATE RESULT
# Extract the intercept and coefficient from your model.
intercept = model.intercept_.round(2)
coefficient = model.coef_.round(2)[0]

print(f"P2 = {intercept} + ({coefficient} * P2.L1)")

# Testing my predictive model
df_pred_test = pd.DataFrame(
    {
        "y_test": y_test,
        "y_pred": model.predict(X_test)
    }
)
df_pred_test.head()

# Visualizing the prediction
fig = px.line(df_pred_test, labels="P2")
fig.show()






# Watch out for chapters 3, 4, and the final project on Air Quality at Dar es Salaam