# E-commerce Media Performance Optimization Dashboard

A web-based interactive dashboard for analyzing e-commerce media performance metrics including ROAS, ACoS, CTR, CPC, and conversion rates. Built with Flask and Plotly Dash.

## Features

- **File Upload**: Upload CSV files with media performance data
- **Interactive Dashboards**: 
  - Overall performance metrics over time (ROAS, ACoS, CTR, CPC)
  - Ad Group analysis with performance tier segmentation
  - Cost vs Revenue scatter plots
  - Automated insights and recommendations
- **KPI Calculations**: Automatic calculation of ROAS, ACoS, CTR, CPC, and conversion rates
- **Performance Tiering**: Automatic classification of ad groups into High Performer, Monitor, and Needs Optimization categories

## Installation

1. **Prerequisites**: Python 3.8 or higher

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
   
   Or install individually:
   ```bash
   pip install Flask pandas numpy plotly dash dash-bootstrap-components Werkzeug
   ```

## Usage

1. **Start the application**:
   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to:
   ```
   http://localhost:8050
   ```

3. **Upload a CSV file** or click "Load Default Dataset" to use the pre-processed dataset

## CSV File Format

Your CSV file should include the following columns:
- `Ad Group`: Name of the ad group
- `Month`: Month of the data (format: YYYY-MM or month name)
- `Impressions`: Number of impressions
- `Clicks`: Number of clicks
- `Cost`: Total cost
- `Revenue`: Revenue amount
- `Sale Amount`: Additional sale amount (optional, will be added to Revenue)
- `Conversions`: Number of conversions (optional)

The application will automatically calculate:
- `Total_Revenue`: Revenue + Sale Amount
- `ROAS`: Return on Ad Spend (Total_Revenue / Cost)
- `ACoS`: Advertising Cost of Sales (Cost / Total_Revenue)
- `CTR`: Click-Through Rate (Clicks / Impressions)
- `CPC`: Cost Per Click (Cost / Clicks)
- `Performance_Tier`: Classification based on ROAS and ACoS thresholds

## Dashboard Pages

### Main Dashboard
- **Key Metrics Cards**: Total Revenue, Total Cost, Overall ROAS, Overall ACoS
- **Performance Metrics Over Time**: Line charts showing ROAS, ACoS, CTR, and CPC trends
- **Ad Group Analysis**: Bar charts showing performance by tier
- **Cost vs Revenue Analysis**: Scatter plot with performance tier coloring
- **Insights & Recommendations**: Automated insights based on data analysis

## Project Structure

```
project/
├── app.py                          # Main Flask/Dash application
├── templates/
│   └── upload.html                 # File upload page
├── uploads/                        # Directory for uploaded files
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── media_dashboard_dataset.csv     # Default dataset (optional)
└── ecommerce_media_analysis.py    # Original analysis script
```

## Performance Tier Logic

Ad groups are automatically classified into three tiers:

- **High Performer**: ROAS ≥ 3.0 AND ACoS ≤ 0.30
- **Needs Optimization**: ROAS < 2.0 OR ACoS > 0.50
- **Monitor**: All other ad groups (mid-range performance)

## Technologies Used

- **Flask**: Web framework for file upload handling
- **Plotly Dash**: Interactive dashboard framework
- **Pandas**: Data processing and analysis
- **NumPy**: Numerical computations
- **Dash Bootstrap Components**: UI components

## Development

To run in development mode:
```bash
python app.py
```

The application runs on `http://localhost:8050` by default.

## Deployment

### Deploy to Render (Free Hosting)

1. **Create a Render account** at [render.com](https://render.com)

2. **Create a new Web Service**:
   - Connect your GitHub repository
   - Select the repository: `satvik-ahlawat-2004/project`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python app.py`
   - Environment: `Python 3`
   - Plan: Free

3. **Deploy**: Render will automatically deploy your app and provide a live URL like:
   ```
   https://ecommerce-dashboard.onrender.com
   ```

### Alternative: Deploy to Railway

1. **Create a Railway account** at [railway.app](https://railway.app)
2. **New Project** → **Deploy from GitHub repo**
3. Select your repository
4. Railway will auto-detect Python and deploy automatically

### Note on GitHub Pages

GitHub Pages only serves static files and cannot run Python applications. For interactive Dash apps, use Render, Railway, or similar services that support Python runtime.

## License

This project is for portfolio/educational purposes.

## Author

Created for Senior Business Analyst - Ecommerce Media Management portfolio project.

