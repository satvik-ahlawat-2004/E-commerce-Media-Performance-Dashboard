# Web Dashboard Project Summary

## ✅ Project Complete

A fully functional web-based e-commerce media performance dashboard has been created using Flask and Plotly Dash.

## Files Created

### Core Application
- **`app.py`** - Main Flask/Dash application with:
  - File upload functionality
  - Data processing and KPI calculations
  - Interactive dashboard visualizations
  - Automated insights generation

### Templates
- **`templates/upload.html`** - Beautiful file upload page with Bootstrap styling

### Configuration
- **`requirements.txt`** - All Python dependencies
- **`README.md`** - Comprehensive documentation
- **`.gitignore`** - Git ignore rules

### Documentation
- **`resume_bullet_points_webapp.txt`** - Resume bullet points for the web application project

## Features Implemented

### 1. File Upload System
- ✅ Flask-based file upload page
- ✅ CSV file validation
- ✅ Secure file handling
- ✅ Support for drag-and-drop in Dash interface

### 2. Data Processing
- ✅ Automatic KPI calculation (ROAS, ACoS, CTR, CPC)
- ✅ Performance tier classification
- ✅ Handles both raw and pre-processed datasets
- ✅ Flexible column name handling

### 3. Dashboard Visualizations
- ✅ Key metrics cards (Revenue, Cost, ROAS, ACoS)
- ✅ Time series charts for performance metrics
- ✅ Ad group analysis bar charts
- ✅ Cost vs Revenue scatter plots
- ✅ Performance tier color coding

### 4. Insights & Recommendations
- ✅ Automated performance tier distribution analysis
- ✅ Top performer identification
- ✅ Optimization opportunity detection
- ✅ Budget allocation insights
- ✅ Overall performance assessment

## How to Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the application:**
   ```bash
   python app.py
   ```

3. **Open browser:**
   Navigate to `http://localhost:5000`

4. **Upload data:**
   - Use the upload page to upload a CSV file, OR
   - Click "Load Default Dataset" to use `media_dashboard_dataset.csv`

## Dashboard Pages

### Main Dashboard (`/dashboard/`)
- File upload interface (drag-and-drop or click to select)
- Key performance metrics cards
- Interactive charts and visualizations
- Automated insights and recommendations

### Upload Page (`/`)
- Clean, modern file upload interface
- Redirects to dashboard after upload

## Technical Stack

- **Backend:** Flask 3.0.0
- **Dashboard:** Plotly Dash 2.14.2
- **Data Processing:** Pandas 2.1.3, NumPy 1.26.2
- **Visualization:** Plotly 5.18.0
- **UI Components:** Dash Bootstrap Components 1.5.0

## Data Requirements

### Required Columns:
- Ad Group
- Month
- Impressions
- Clicks
- Cost
- Revenue

### Optional Columns:
- Sale Amount (added to Revenue)
- Conversions (for conversion rate calculation)

### Auto-Calculated:
- Total_Revenue
- ROAS
- ACoS
- CTR
- CPC
- Performance_Tier

## Performance Tier Logic

- **High Performer:** ROAS ≥ 3.0 AND ACoS ≤ 0.30
- **Needs Optimization:** ROAS < 2.0 OR ACoS > 0.50
- **Monitor:** All other ad groups

## Next Steps

1. Test the application with your dataset
2. Customize visualizations as needed
3. Add additional features (export, filters, etc.)
4. Deploy to a web server (Heroku, AWS, etc.) for production use

## Portfolio Use

This project demonstrates:
- Full-stack web development (Flask + Dash)
- Data processing and analytics
- Interactive data visualization
- Automated business intelligence
- E-commerce/media performance marketing expertise

Use the resume bullet points in `resume_bullet_points_webapp.txt` for your portfolio!

