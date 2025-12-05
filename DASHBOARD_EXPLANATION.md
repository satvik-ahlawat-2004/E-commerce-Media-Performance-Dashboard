# E-commerce Media Performance Dashboard - Implementation Explanation

## Data Flow: Upload → Parsing → KPIs → Dashboard

### 1. **File Upload/Loading** (`load_data` callback)
   - **Input**: User uploads CSV via `dcc.Upload` OR clicks "Load Default Dataset" button
   - **Processing**:
     - If uploaded: Decodes base64 content → Reads CSV into pandas DataFrame
     - If default: Reads `media_dashboard_dataset.csv` from workspace
   - **Storage**: Processed DataFrame is stored in `dcc.Store` component (converted to dict for JSON serialization)
   - **Output**: Success/error message displayed in upload status area

### 2. **KPI Calculation** (`process_uploaded_data` function)
   - **Input**: Raw DataFrame with columns: Ad Group, Month, Impressions, Clicks, Cost, Revenue, Sale Amount, etc.
   - **Calculations**:
     - `Total_Revenue = Revenue + Sale Amount`
     - `ROAS = Total_Revenue / Cost` (handles divide-by-zero)
     - `ACoS = Cost / Total_Revenue` (handles divide-by-zero)
     - `CTR = Clicks / Impressions` (if not already present)
     - `CPC = Cost / Clicks` (if not already present)
   - **Output**: DataFrame with all calculated KPIs

### 3. **Dashboard Rendering** (`update_dashboard` callback)
   - **Input**: Data from `dcc.Store` component
   - **Processing**:
     - Converts stored dict back to DataFrame
     - Calculates aggregate KPIs (totals, averages)
     - Creates visualizations:
       - KPI Cards: 7 cards showing key metrics
       - Time-series chart: Revenue and Cost over time
       - ROAS bar chart: Top 15 ad groups by ROAS
       - DataTable: Ad Group performance summary
   - **Output**: Complete dashboard HTML with all components

### 4. **State Management**
   - Uses `dcc.Store` to persist DataFrame between callbacks
   - When new file is uploaded, `data-store` updates → triggers `update_dashboard` → all charts refresh
   - When no data: Dashboard shows "Please upload..." message

## How to Run Locally

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

Required packages:
- dash
- dash-bootstrap-components
- pandas
- numpy
- plotly

### Step 2: Run the Application
```bash
python app.py
```

### Step 3: Open in Browser
Navigate to:
```
http://127.0.0.1:8050
```

### Step 4: Use the Dashboard
1. **Upload CSV**: Drag and drop a CSV file or click to select
2. **Load Default**: Click "Load Default Dataset" button to load `media_dashboard_dataset.csv`
3. **View Dashboard**: Once data is loaded, KPI cards, charts, and table appear below upload section

## Dashboard Components

### KPI Cards (Top Row)
- Total Impressions
- Total Clicks
- Total Conversions
- Total Cost
- Total Revenue
- Avg ROAS
- Avg ACoS

### Charts
1. **Time-Series Chart**: Revenue and Cost lines over time (Month on x-axis)
2. **ROAS Bar Chart**: Top 15 Ad Groups by ROAS (horizontal bars)

### Table
- **Ad Group Performance Summary**: Sortable, filterable DataTable with:
  - Ad Group
  - Impressions, Clicks, CTR, Conversions
  - Cost, Total Revenue
  - ROAS, ACoS
  - P&L

## Code Structure

### Key Functions
- `process_uploaded_data(df)`: Calculates all KPIs from raw data
- `aggregate_by_adgroup_month(df)`: Aggregates data at Ad Group x Month level
- `create_time_series_chart(df)`: Creates revenue/cost time-series chart
- `create_roas_bar_chart(df, top_n)`: Creates ROAS bar chart
- `create_adgroup_table(df)`: Creates DataTable with ad group metrics

### Key Callbacks
- `load_data()`: Handles file upload/default load, stores data in `dcc.Store`
- `update_dashboard()`: Reads from `dcc.Store`, creates and displays dashboard

## Notes

- The app automatically loads the default dataset (`media_dashboard_dataset.csv`) on initial page load if it exists
- All KPIs are calculated on-the-fly from the uploaded data
- Charts and tables update automatically when new data is loaded
- The dashboard only appears when data is successfully loaded

