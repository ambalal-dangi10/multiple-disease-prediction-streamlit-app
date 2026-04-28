import pandas as pd
import plotly.express as px

def generate_charts(history_data):
    df = pd.DataFrame(history_data, columns=["Username","Disease","Result","Risk","Date"])
    count_df = df["Disease"].value_counts().reset_index()
    count_df.columns = ["Disease","Count"]

    pie = px.pie(count_df, names="Disease", values="Count", title="Prediction Distribution")
    bar = px.bar(count_df, x="Disease", y="Count", title="Total Predictions")

    return pie, bar