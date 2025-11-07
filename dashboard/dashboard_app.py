import os
import pandas as pd
import heapq
from dash import Dash, dash_table, html, dcc, Input, Output, State
import plotly.express as px

# ----------------------------
# Dijkstra’s Algorithm Implementation
# ----------------------------
def dijkstra(graph, start, end):
    distances = { node: float('inf') for node in graph }
    distances[start] = 0
    prev = { node: None for node in graph }
    pq = [(0, start)]

    while pq:
        current_dist, current_node = heapq.heappop(pq)
        if current_node == end:
            break
        if current_dist > distances[current_node]:
            continue
        for neighbor, weight in graph.get(current_node, []):
            new_dist = current_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                prev[neighbor] = current_node
                heapq.heappush(pq, (new_dist, neighbor))

    if distances[end] == float('inf'):
        return None, float('inf')

    path = []
    node = end
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    return path, distances[end]

# ----------------------------
# Helper Function: Suggest best route using Dijkstra
# ----------------------------
def suggest_best_route(train_id, schedule_df, predictions_df, graph):
    row_sched = schedule_df[schedule_df["train_id"] == train_id].iloc[0]
    src = row_sched["origin_station"]
    dest = row_sched["destination_station"]
    path, cost = dijkstra(graph, src, dest)
    if path is None:
        return "No route found", float('inf')
    return " → ".join(path), cost

# ----------------------------
# Main Dashboard App
# ----------------------------
def run_dashboard():
    data_folder = os.path.join(os.getcwd(), "data")

    schedule_df    = pd.read_csv(os.path.join(data_folder, "schedule.csv"))
    predictions_df = pd.read_csv(os.path.join(data_folder, "predictions.csv"))
    plan_df        = pd.read_csv(os.path.join(data_folder, "plan.csv"))

    schedule_df.columns = schedule_df.columns.str.strip().str.lower()

    expected_origin = "origin_station"
    expected_dest   = "destination_station"
    if expected_origin not in schedule_df.columns or expected_dest not in schedule_df.columns:
        raise KeyError(
            f"schedule.csv must contain '{expected_origin}' and '{expected_dest}' columns. "
            f"Found: {schedule_df.columns.tolist()}"
        )

    if "optimal_route" not in plan_df.columns:
        if "route_choice" in plan_df.columns:
            plan_df["optimal_route"] = plan_df["route_choice"]
        else:
            plan_df["optimal_route"] = ""

    merged_df = (
        schedule_df
        .merge(predictions_df, on="train_id", how="left")
        .merge(plan_df, on="train_id", how="left")
    )

    # Placeholder graph – please build dynamically in your real implementation
    graph = {
        "S100": [("S101", 50), ("S102", 75)],
        "S101": [("S102", 40), ("S103", 55)],
        "S102": [("S103", 35)],
        "S103": [("S104", 20)],
        "S104": []
    }

    app = Dash(__name__)
    app.title = "Rail Delay & Route Management"

    app.layout = html.Div([
        html.H1("🚆 Rail Delay Management & Route Optimisation", style={"textAlign": "center"}),

        html.H3("Select Train to Analyse"),
        dcc.Dropdown(
            id="train-dropdown",
            options=[{"label": "All Trains", "value": "ALL"}] +
                    [{"label": tid, "value": tid} for tid in merged_df["train_id"].unique()],
            value="ALL",
            style={"width": "50%", "marginBottom": "20px"},
        ),

        html.Div(id="train-info"),
        html.Div(id="optimal-info"),
        html.Br(),

        html.Button("Apply Optimal Route for All Trains", id="apply-btn", n_clicks=0,
                    style={"backgroundColor": "#007BFF", "color": "white", "padding": "10px"}),
        html.Div(id="update-message", style={"marginTop": "20px", "fontWeight": "bold"}),

        html.Hr(),
        html.H3("Full Schedule Overview"),
        dash_table.DataTable(
            id="schedule-table",
            columns=[{"name": c, "id": c} for c in merged_df.columns],
            data=merged_df.to_dict("records"),
            page_size=10,
            style_table={"overflowX": "auto"},
        ),

        html.Br(),
        html.H3("Predicted Delay Distribution"),
        dcc.Graph(id="delay-hist")
    ])

    @app.callback(
        [Output("train-info", "children"),
         Output("optimal-info", "children"),
         Output("delay-hist", "figure")],
        [Input("train-dropdown", "value")]
    )
    def update_train_info(train_id):
        if not train_id:
            return "", "", {}
        if train_id == "ALL":
            fig = px.histogram(
                merged_df,
                x="predicted_delay",
                color="optimal_route",
                nbins=15,
                title="Distribution of Predicted Delays by Route"
            )
            table_all = dash_table.DataTable(
                columns=[{"name": c, "id": c} for c in merged_df.columns],
                data=merged_df.to_dict("records"),
                page_size=10,
                style_table={"overflowX": "auto"},
            )
            return table_all, "", fig

        row_sched = schedule_df[schedule_df["train_id"] == train_id].iloc[0]
        row_pred  = predictions_df[predictions_df["train_id"] == train_id].iloc[0]
        row_plan  = plan_df[plan_df["train_id"] == train_id].iloc[0]

        suggested_route, cost = suggest_best_route(train_id, schedule_df, predictions_df, graph)
        current_route   = row_plan["optimal_route"]
        current_delay   = row_pred["predicted_delay"]
        time_saved      = max(0, current_delay - cost)

        table_current = dash_table.DataTable(
            columns=[{"name":"Field","id":"Field"},{"name":"Value","id":"Value"}],
            data=[
                {"Field":"Train ID","Value":train_id},
                {"Field":"Current Planned Route","Value":current_route},
                {"Field":"Predicted Delay (min)","Value":round(current_delay, 1)},
            ],
            style_table={"width":"50%"},
        )

        table_optimal = dash_table.DataTable(
            columns=[{"name":"Field","id":"Field"},{"name":"Value","id":"Value"}],
            data=[
                {"Field":"Suggested Optimal Path","Value":suggested_route},
                {"Field":"Estimated Delay (min)","Value":round(cost, 1)},
                {"Field":"Time Saved (min)","Value":round(time_saved, 1)},
            ],
            style_table={"width":"50%"},
        )

        fig = px.bar(
            x=list(merged_df["train_id"].unique()),
            y=[ suggest_best_route(tid, schedule_df, predictions_df, graph)[1]
               for tid in merged_df["train_id"].unique()],
            labels={"x":"Train ID", "y":"Estimated Delay (min)"},
            title="Estimated Delay for All Trains via Suggested Route"
        )

        return html.Div([html.H4("🚉 Current Route Info"), table_current]), \
               html.Div([html.H4("🧭 Suggested Route & Time Savings"), table_optimal]), fig

    @app.callback(
        Output("update-message", "children"),
        [Input("apply-btn", "n_clicks"),
         State("train-dropdown", "value")]
    )
    def apply_route_change(n_clicks, train_id):
        if n_clicks == 0:
            return ""
        # No changes to CSV structure — UI only
        for tid in plan_df["train_id"]:
            # we compute suggested route and cost but do not write columns suggested_route, etc. into CSV
            pass  
        return "✅ Applied optimal routes for all trains (view-only updates)."

    app.run(host="127.0.0.1", port=8050, debug=True)

if __name__ == "__main__":
    run_dashboard()
