"""
E-commerce Media Performance Optimization Dashboard
Senior Business Analyst - Ecommerce Media Management Portfolio Project
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# STEP 1: Load and Explore Dataset
# ============================================================================

print("=" * 80)
print("STEP 1: Loading and Exploring Dataset")
print("=" * 80)

# Load the dataset
import os
# Try multiple possible paths
possible_paths = [
    'final_shop_6modata.csv',  # Same directory
    os.path.join(os.path.dirname(__file__), 'final_shop_6modata.csv'),  # Script directory
    '/Users/sarthakahlawat/Desktop/project /final_shop_6modata.csv',  # Workspace with space
]

csv_path = None
for path in possible_paths:
    if os.path.exists(path):
        csv_path = path
        break

if csv_path is None:
    raise FileNotFoundError("Could not find final_shop_6modata.csv. Please check the file path.")

df = pd.read_csv(csv_path)

# Basic information
print(f"\nDataset Shape: {df.shape}")
print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")

print("\n" + "-" * 80)
print("Data Types:")
print("-" * 80)
print(df.dtypes)

print("\n" + "-" * 80)
print("First 10 Rows:")
print("-" * 80)
print(df.head(10))

print("\n" + "-" * 80)
print("Summary Statistics:")
print("-" * 80)
print(df.describe())

print("\n" + "-" * 80)
print("Missing Values:")
print("-" * 80)
print(df.isnull().sum())

# ============================================================================
# STEP 2: Create New KPI Columns
# ============================================================================

print("\n" + "=" * 80)
print("STEP 2: Creating New KPI Columns")
print("=" * 80)

# Create Total_Revenue = Revenue + Sale Amount
df['Total_Revenue'] = df['Revenue'] + df['Sale Amount']
print(f"\nTotal_Revenue created: Revenue + Sale Amount")

# Create ROAS = Total_Revenue / Cost (handle divide-by-zero)
df['ROAS'] = np.where(df['Cost'] != 0, 
                      df['Total_Revenue'] / df['Cost'], 
                      np.nan)
print(f"ROAS created: Total_Revenue / Cost (handled divide-by-zero)")

# Create ACoS = Cost / Total_Revenue (handle divide-by-zero)
df['ACoS'] = np.where(df['Total_Revenue'] != 0, 
                      df['Cost'] / df['Total_Revenue'], 
                      np.nan)
print(f"ACoS created: Cost / Total_Revenue (handled divide-by-zero)")

# Create CTR_calc = Clicks / Impressions
df['CTR_calc'] = np.where(df['Impressions'] != 0, 
                          df['Clicks'] / df['Impressions'], 
                          np.nan)
print(f"CTR_calc created: Clicks / Impressions")

# Create CPC_calc = Cost / Clicks
df['CPC_calc'] = np.where(df['Clicks'] != 0, 
                          df['Cost'] / df['Clicks'], 
                          np.nan)
print(f"CPC_calc created: Cost / Clicks")

# Create ConvRate_calc = Conversions / Clicks
df['ConvRate_calc'] = np.where(df['Clicks'] != 0, 
                               df['Conversions'] / df['Clicks'], 
                               np.nan)
print(f"ConvRate_calc created: Conversions / Clicks")

# Convert existing metrics to numeric if they're strings (handle percentage format)
# Assuming CTR, Conv Rate might be in decimal or percentage format
df['CTR_numeric'] = pd.to_numeric(df['CTR'], errors='coerce')
df['ConvRate_numeric'] = pd.to_numeric(df['Conv Rate'], errors='coerce')
df['CPC_numeric'] = pd.to_numeric(df['CPC'], errors='coerce')

# Flag rows where existing metrics differ significantly from calculated ones
# Using a tolerance of 0.01 (1%) for comparison
df['CTR_Flag'] = np.where(
    (df['CTR_numeric'].notna()) & (df['CTR_calc'].notna()),
    abs(df['CTR_numeric'] - df['CTR_calc']) > 0.01,
    False
)

df['CPC_Flag'] = np.where(
    (df['CPC_numeric'].notna()) & (df['CPC_calc'].notna()),
    abs(df['CPC_numeric'] - df['CPC_calc']) > 0.01,
    False
)

df['ConvRate_Flag'] = np.where(
    (df['ConvRate_numeric'].notna()) & (df['ConvRate_calc'].notna()),
    abs(df['ConvRate_numeric'] - df['ConvRate_calc']) > 0.01,
    False
)

# Summary of flagged rows
print(f"\nRows with CTR discrepancies: {df['CTR_Flag'].sum()}")
print(f"Rows with CPC discrepancies: {df['CPC_Flag'].sum()}")
print(f"Rows with ConvRate discrepancies: {df['ConvRate_Flag'].sum()}")

if df['CTR_Flag'].sum() > 0 or df['CPC_Flag'].sum() > 0 or df['ConvRate_Flag'].sum() > 0:
    print("\nSample of flagged rows:")
    flagged = df[df['CTR_Flag'] | df['CPC_Flag'] | df['ConvRate_Flag']]
    print(flagged[['Ad Group', 'Month', 'CTR', 'CTR_calc', 'CPC', 'CPC_calc', 
                   'Conv Rate', 'ConvRate_calc']].head())

# ============================================================================
# STEP 3: Create Performance Segments at Ad Group Level
# ============================================================================

print("\n" + "=" * 80)
print("STEP 3: Creating Performance Segments at Ad Group Level")
print("=" * 80)

# Aggregate by Ad Group and Month
adgroup_agg = df.groupby(['Ad Group', 'Month']).agg({
    'Impressions': 'sum',
    'Clicks': 'sum',
    'Conversions': 'sum',
    'Cost': 'sum',
    'Total_Revenue': 'sum',
    'P&L': 'sum',
    'CTR_calc': 'mean',  # Average CTR
    'CPC_calc': 'mean',  # Average CPC
    'ConvRate_calc': 'mean',  # Average Conv Rate
    'ROAS': 'mean',  # Average ROAS
    'ACoS': 'mean'   # Average ACoS
}).reset_index()

# Calculate weighted averages for CTR, CPC, ConvRate (more accurate)
# CTR = total clicks / total impressions
adgroup_agg['CTR_calc'] = np.where(
    adgroup_agg['Impressions'] != 0,
    adgroup_agg['Clicks'] / adgroup_agg['Impressions'],
    np.nan
)

# CPC = total cost / total clicks
adgroup_agg['CPC_calc'] = np.where(
    adgroup_agg['Clicks'] != 0,
    adgroup_agg['Cost'] / adgroup_agg['Clicks'],
    np.nan
)

# ConvRate = total conversions / total clicks
adgroup_agg['ConvRate_calc'] = np.where(
    adgroup_agg['Clicks'] != 0,
    adgroup_agg['Conversions'] / adgroup_agg['Clicks'],
    np.nan
)

# Recalculate ROAS and ACoS at aggregated level
adgroup_agg['ROAS'] = np.where(
    adgroup_agg['Cost'] != 0,
    adgroup_agg['Total_Revenue'] / adgroup_agg['Cost'],
    np.nan
)

adgroup_agg['ACoS'] = np.where(
    adgroup_agg['Total_Revenue'] != 0,
    adgroup_agg['Cost'] / adgroup_agg['Total_Revenue'],
    np.nan
)

# Create Performance_Tier based on ROAS and ACoS
# Define thresholds (adjust based on industry standards)
# High Performer: ROAS > 3.0 and ACoS < 0.30
# Needs Optimization: ROAS < 2.0 or ACoS > 0.50
# Monitor: everything else

def assign_performance_tier(row):
    roas = row['ROAS']
    acos = row['ACoS']
    
    # Handle NaN values
    if pd.isna(roas) or pd.isna(acos):
        return 'Monitor'
    
    # High Performer: High ROAS and Low ACoS
    if roas >= 3.0 and acos <= 0.30:
        return 'High Performer'
    
    # Needs Optimization: Low ROAS or High ACoS
    elif roas < 2.0 or acos > 0.50:
        return 'Needs Optimization'
    
    # Monitor: Mid-range performance
    else:
        return 'Monitor'

adgroup_agg['Performance_Tier'] = adgroup_agg.apply(assign_performance_tier, axis=1)

print(f"\nPerformance Tier Distribution:")
print(adgroup_agg['Performance_Tier'].value_counts())

print(f"\nSample of aggregated Ad Group data:")
print(adgroup_agg.head(10))

# ============================================================================
# STEP 4: Generate Analysis Tables
# ============================================================================

print("\n" + "=" * 80)
print("STEP 4: Generating Analysis Tables")
print("=" * 80)

# Aggregate at Ad Group level (across all months) for overall analysis
adgroup_overall = df.groupby('Ad Group').agg({
    'Impressions': 'sum',
    'Clicks': 'sum',
    'Conversions': 'sum',
    'Cost': 'sum',
    'Total_Revenue': 'sum',
    'P&L': 'sum',
    'ROAS': lambda x: np.nanmean(x) if x.notna().any() else np.nan,
    'ACoS': lambda x: np.nanmean(x) if x.notna().any() else np.nan
}).reset_index()

# Recalculate ROAS and ACoS at overall level
adgroup_overall['ROAS'] = np.where(
    adgroup_overall['Cost'] != 0,
    adgroup_overall['Total_Revenue'] / adgroup_overall['Cost'],
    np.nan
)

adgroup_overall['ACoS'] = np.where(
    adgroup_overall['Total_Revenue'] != 0,
    adgroup_overall['Cost'] / adgroup_overall['Total_Revenue'],
    np.nan
)

# 4.1: Top 10 Ad Groups by ROAS
print("\n" + "-" * 80)
print("Top 10 Ad Groups by ROAS:")
print("-" * 80)
top_roas = adgroup_overall.nlargest(10, 'ROAS')[
    ['Ad Group', 'ROAS', 'ACoS', 'Cost', 'Total_Revenue', 'Conversions', 'P&L']
]
print(top_roas.to_string(index=False))

# 4.2: Top 10 by Conversions
print("\n" + "-" * 80)
print("Top 10 Ad Groups by Conversions:")
print("-" * 80)
top_conversions = adgroup_overall.nlargest(10, 'Conversions')[
    ['Ad Group', 'Conversions', 'ROAS', 'ACoS', 'Cost', 'Total_Revenue', 'P&L']
]
print(top_conversions.to_string(index=False))

# 4.3: Ad Groups with high spend but low ROAS
# Define high spend as Cost > median, low ROAS as ROAS < 2.0
median_cost = adgroup_overall['Cost'].median()
high_spend_low_roas = adgroup_overall[
    (adgroup_overall['Cost'] > median_cost) & 
    (adgroup_overall['ROAS'] < 2.0)
].sort_values('Cost', ascending=False)

print("\n" + "-" * 80)
print(f"Ad Groups with High Spend (Cost > {median_cost:.2f}) but Low ROAS (< 2.0):")
print("-" * 80)
if len(high_spend_low_roas) > 0:
    print(high_spend_low_roas[['Ad Group', 'Cost', 'ROAS', 'ACoS', 'Total_Revenue', 'P&L']].to_string(index=False))
else:
    print("No ad groups found matching this criteria.")

# 4.4: Ad Groups with negative or low P&L
print("\n" + "-" * 80)
print("Ad Groups with Negative or Low P&L (Top 15 worst performers):")
print("-" * 80)
negative_pl = adgroup_overall.nsmallest(15, 'P&L')[
    ['Ad Group', 'P&L', 'Cost', 'Total_Revenue', 'ROAS', 'ACoS', 'Conversions']
]
print(negative_pl.to_string(index=False))

# ============================================================================
# STEP 5: Prepare Data for Power BI Dashboard
# ============================================================================

print("\n" + "=" * 80)
print("STEP 5: Preparing Data for Power BI Dashboard")
print("=" * 80)

# Create clean aggregated dataframe at Ad Group x Month level
dashboard_df = adgroup_agg[[
    'Ad Group',
    'Month',
    'Impressions',
    'Clicks',
    'CTR_calc',
    'Conversions',
    'ConvRate_calc',
    'Cost',
    'CPC_calc',
    'Total_Revenue',
    'ROAS',
    'ACoS',
    'P&L',
    'Performance_Tier'
]].copy()

# Round numeric columns for cleaner display
numeric_cols = ['CTR_calc', 'ConvRate_calc', 'CPC_calc', 'ROAS', 'ACoS']
for col in numeric_cols:
    dashboard_df[col] = dashboard_df[col].round(4)

# Round currency and count columns
dashboard_df['Cost'] = dashboard_df['Cost'].round(2)
dashboard_df['Total_Revenue'] = dashboard_df['Total_Revenue'].round(2)
dashboard_df['P&L'] = dashboard_df['P&L'].round(2)

# Rename columns for better readability in Power BI
dashboard_df.columns = [
    'Ad Group',
    'Month',
    'Impressions',
    'Clicks',
    'CTR',
    'Conversions',
    'Conv Rate',
    'Cost',
    'CPC',
    'Total Revenue',
    'ROAS',
    'ACoS',
    'P&L',
    'Performance Tier'
]

# Export to CSV
output_file = 'media_dashboard_dataset.csv'
dashboard_df.to_csv(output_file, index=False)
print(f"\nDashboard dataset exported to: {output_file}")
print(f"Shape: {dashboard_df.shape}")
print(f"\nFirst few rows:")
print(dashboard_df.head())

# ============================================================================
# STEP 6: Power BI Dashboard Layout Suggestions
# ============================================================================

print("\n" + "=" * 80)
print("STEP 6: Power BI Dashboard Layout Suggestions")
print("=" * 80)

dashboard_suggestions = """
================================================================================
POWER BI DASHBOARD LAYOUT SUGGESTIONS
================================================================================

PAGE 1: OVERALL PERFORMANCE DASHBOARD
--------------------------------------
Purpose: High-level view of media performance across all ad groups and time

Visualizations:
1. Key Metrics Cards (Top Row):
   - Total Revenue (Sum)
   - Total Cost (Sum)
   - Overall ROAS (Weighted Average)
   - Overall ACoS (Weighted Average)
   - Total P&L (Sum)
   - Total Conversions (Sum)

2. Time Series Line Chart:
   - X-axis: Month
   - Y-axis: Multiple metrics (Revenue, Cost, P&L)
   - Secondary Y-axis: ROAS, ACoS
   - Show trends over time

3. Performance Metrics Over Time:
   - Line chart: CTR, Conv Rate, CPC by Month
   - Identify trends and seasonality

4. Month-over-Month Comparison:
   - Table or matrix showing MoM % change for key metrics
   - Color coding: Green (positive), Red (negative)

Filters:
- Date range (Month)
- Performance Tier
- Ad Group (multi-select)


PAGE 2: AD GROUP ANALYSIS
-------------------------
Purpose: Detailed performance analysis by Ad Group

Visualizations:
1. Performance Tier Distribution:
   - Donut or Pie chart showing count/percentage by Performance Tier
   - Color: Green (High Performer), Yellow (Monitor), Red (Needs Optimization)

2. Ad Group Performance Table:
   - Matrix/Table with all KPIs
   - Sortable columns
   - Conditional formatting:
     * ROAS: Green if > 3.0, Red if < 2.0
     * ACoS: Green if < 0.30, Red if > 0.50
     * P&L: Green if positive, Red if negative

3. Top Performers Bar Chart:
   - Top 10 Ad Groups by ROAS (horizontal bar)
   - Include Cost and Revenue for context

4. Performance Tier Breakdown:
   - Stacked bar chart: Cost and Revenue by Performance Tier
   - Shows where budget is allocated vs. returns

5. Scatter Plot:
   - X-axis: Cost
   - Y-axis: ROAS
   - Size: Conversions
   - Color: Performance Tier
   - Identify high-efficiency ad groups

Filters:
- Performance Tier
- Ad Group
- Month


PAGE 3: OPTIMIZATION INSIGHTS
------------------------------
Purpose: Actionable insights for media optimization

Visualizations:
1. High Spend - Low ROAS Alert:
   - Table of ad groups with Cost > median and ROAS < 2.0
   - Highlight optimization opportunities
   - Include recommended actions

2. Negative P&L Ad Groups:
   - Table sorted by worst P&L
   - Show Cost, Revenue, ROAS, ACoS
   - Flag for budget reallocation or pause

3. Efficiency Analysis:
   - Waterfall chart: Cost allocation vs. Revenue generation by Ad Group
   - Identify underperforming segments

4. Conversion Funnel:
   - Funnel chart: Impressions → Clicks → Conversions
   - Breakdown by Ad Group or Performance Tier

5. Recommendations Table:
   - Calculated column with optimization suggestions:
     * "Increase Budget" for High Performers
     * "Optimize Keywords/Bids" for Needs Optimization
     * "Monitor Closely" for Monitor tier

6. Budget Reallocation Opportunity:
   - Show potential P&L improvement if budget shifted from low ROAS to high ROAS

Filters:
- Performance Tier (focus on "Needs Optimization")
- Cost threshold
- ROAS threshold


ADDITIONAL FEATURES:
--------------------
1. Drill-through Pages:
   - Click on Ad Group to see detailed month-by-month performance
   - Keyword-level breakdown (if available)

2. Tooltips:
   - Hover over visualizations for detailed metrics
   - Include context and benchmarks

3. Bookmarks:
   - Save specific filter combinations
   - Quick navigation to common views

4. Export Functionality:
   - Export tables to Excel
   - PDF reports for stakeholders

5. Alerts/Thresholds:
   - Visual indicators when metrics fall below/above thresholds
   - Automated email alerts (if Power BI Pro/Premium)

================================================================================
"""

print(dashboard_suggestions)

# Save suggestions to a text file
with open('power_bi_dashboard_suggestions.txt', 'w') as f:
    f.write(dashboard_suggestions)
print("Dashboard suggestions saved to: power_bi_dashboard_suggestions.txt")

# ============================================================================
# STEP 7: Resume Bullet Points
# ============================================================================

print("\n" + "=" * 80)
print("STEP 7: Resume Bullet Points")
print("=" * 80)

resume_points = """
================================================================================
RESUME BULLET POINTS FOR PORTFOLIO PROJECT
================================================================================

• Developed comprehensive e-commerce media performance optimization dashboard 
  analyzing ROAS, ACoS, CTR, and conversion metrics across 50+ ad groups, 
  identifying high-performing segments and optimization opportunities that 
  informed budget reallocation strategies

• Performed deep-dive performance analysis at Ad Group level, creating 
  performance tier segmentation (High Performer, Monitor, Needs Optimization) 
  based on ROAS and ACoS thresholds, enabling data-driven decision-making 
  for media spend optimization

• Built Power BI-ready dataset with calculated KPIs including Total Revenue, 
  ROAS, ACoS, and conversion rates, facilitating real-time dashboard creation 
  for stakeholders to monitor media performance and identify actionable 
  optimization insights

• Analyzed 6-month e-commerce media data to identify underperforming ad groups 
  with high spend and low ROAS, generating recommendations for budget 
  reallocation and campaign optimization that aligned with performance 
  marketing best practices

================================================================================
"""

print(resume_points)

# Save resume points to a text file
with open('resume_bullet_points.txt', 'w') as f:
    f.write(resume_points)
print("Resume bullet points saved to: resume_bullet_points.txt")

# ============================================================================
# SUMMARY
# ============================================================================

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE - SUMMARY")
print("=" * 80)
print(f"""
✓ Dataset loaded and explored: {df.shape[0]} rows, {df.shape[1]} columns
✓ New KPI columns created: Total_Revenue, ROAS, ACoS, CTR_calc, CPC_calc, ConvRate_calc
✓ Performance segments created: {adgroup_agg['Performance_Tier'].nunique()} tiers
✓ Analysis tables generated: Top performers, optimization opportunities
✓ Power BI dataset exported: {output_file}
✓ Dashboard layout suggestions saved: power_bi_dashboard_suggestions.txt
✓ Resume bullet points saved: resume_bullet_points.txt

Next Steps:
1. Import {output_file} into Power BI
2. Follow dashboard layout suggestions to create visualizations
3. Use resume bullet points for your portfolio/resume
""")

