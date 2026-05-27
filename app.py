from flask import Flask, request, jsonify
import pandas as pd

app = Flask(__name__)
app.json.sort_keys = False

class CleaningReport:
    def __init__(self):
        self.entries = []

    def add(self, action, details="", column=None):
        entry = {}
        
        entry["action"] = action

        if column is not None:
            entry["column"] = column

        entry["details"] = details
        
        self.entries.append(entry)

def remove_missing(df, report, _):
    """Remove rows containing missing or null values from the dataframe.

    This function scans the input DataFrame for any missing values (NaN/None), logs
    the count of affected rows to the provided CleaningReport object, and returns 
    a filtered copy of the DataFrame.

    Args:
        df (DataFrame): The dataframe being checked for missing values.
        report (CleaningReport): A CleaningReport object used to log cleaning actions.
        _ (any): Unused placeholder parameter required for interface compatibility.

    Returns:
        DataFrame: The dataframe with rows containing missing values removed.
    """
    count = df.isna().any(axis=1).sum()
    row_string = "row" if count == 1 else "rows"
    report_string = f"Removed {count} {row_string} with missing or null values."
    
    report.add(action="remove_missing", details=report_string)
    return df.dropna()

def drop_duplicates(df, report, _):
    count = df.duplicated().sum()
    row_string = "row" if count == 1 else "rows"
    report_string = f"Removed {count} duplicate {row_string}."
    
    report.add(action="drop_duplicates", details=report_string)
    
    return df.drop_duplicates()

def fix_data_types(df, report, fixes=None):
    if fixes is None:
        report.add(action="fix_data_types", details="No fixes/columns listed")
    
    else:
        for column in fixes.get("force_float", []):
            if column in df.columns:
                df[column] = pd.to_numeric(df[column], errors="coerce")
                report.add("force_float", details=f'Converted {column} to float. Invalid values were changed to null.')
            else:
                report.add("force_float", details=f'Column {column} was not found.')
        
        for column in fixes.get("force_int", []):
            if column in df.columns:
                df[column] = pd.to_numeric(df[column], errors="coerce").astype("Int64")
                report.add("force_int", details=f'Converted {column} to int64. Invalid values were changed to null.')
            else:
                report.add("force_int", details=f'Column {column} was not found.')
    
    return df

# Add references to helper functions here
ACTIONS = {
    "remove_missing": remove_missing,
    "drop_duplicates": drop_duplicates,
    "fix_data_types": fix_data_types
}


@app.route('/api/clean', methods=['POST'])
def clean_data():
    req_data = request.get_json()
    
    if not req_data:
        return jsonify({"error": "Invalid JSON"}), 400

    items = req_data.get("data", [])
    requested_actions = req_data.get("actions", [])
 
    if not items:
        return jsonify({"error": "No data provided"}), 400

    if not requested_actions:
        return jsonify({"error": "No requested actions provided"}), 400   
    
    try:
        df = pd.DataFrame(items)

    except Exception:
        return jsonify({"error": "Could not convert data into dataframe"}), 400 

    response = {
        "cleaned_dataframe": df,
        "applied_cleaning": [],
        "unknown_cleaning": [],
        "cleaning_report": []
    }
    
    report = CleaningReport()
    
    for action_request in requested_actions:
        action = action_request.get("action", "missing_action")
        fixes = action_request.get("fixes", {})
        
        if action in ACTIONS:
            response["applied_cleaning"].append(action)
            response["cleaned_dataframe"] = ACTIONS[action](response["cleaned_dataframe"], report, fixes)
        else:
            response["unknown_cleaning"].append(action)
    
    response["cleaning_report"] = report.entries
    response["cleaned_dataframe"] = response["cleaned_dataframe"].to_dict(orient="records")
    
    return jsonify(response)

if __name__ == '__main__':
    app.run(port=5000)