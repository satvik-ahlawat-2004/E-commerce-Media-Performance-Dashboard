"""
E-commerce Media Performance Optimization Dashboard
Web Application using Flask and Plotly Dash

This application allows users to upload a CSV file with media performance data
and view interactive analytics dashboards with KPIs, charts, and tables.
"""

import os
import base64
import io
import pandas as pd
import numpy as np
import plotly.graph_objs as go
import plotly.express as px
import dash
from dash import dcc, html, Input, Output, State, dash_table
import dash_bootstrap_components as dbc

# Initialize Dash app with modern theme
dash_app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css'
    ],
    suppress_callback_exceptions=True
)

# Custom CSS for modern enterprise look
dash_app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            :root {
                --primary-color: #2563eb;
                --secondary-color: #0ea5e9;
                --success-color: #10b981;
                --danger-color: #ef4444;
                --warning-color: #f59e0b;
                --dark-bg: #1e293b;
                --light-bg: #f8fafc;
                --card-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                --card-hover-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            }
            body {
                background-color: var(--light-bg);
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            }
            .kpi-card {
                transition: transform 0.2s, box-shadow 0.2s;
                border-radius: 12px;
                box-shadow: var(--card-shadow);
                border: none;
                height: 100%;
            }
            .kpi-card:hover {
                transform: translateY(-4px);
                box-shadow: var(--card-hover-shadow);
            }
            .chart-container {
                background: white;
                border-radius: 12px;
                padding: 20px;
                box-shadow: var(--card-shadow);
                margin-bottom: 24px;
            }
            .table-container {
                background: white;
                border-radius: 12px;
                padding: 20px;
                box-shadow: var(--card-shadow);
            }
            .header-nav {
                background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
                color: white;
                padding: 24px 0;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                margin-bottom: 0;
            }
            .footer {
                background: #f1f5f9;
                padding: 20px 0;
                margin-top: 40px;
                border-top: 1px solid #e2e8f0;
                text-align: center;
                color: #64748b;
            }
            .upload-section {
                background: white;
                border-radius: 12px;
                box-shadow: var(--card-shadow);
                margin-bottom: 30px;
            }
            
            /* Improved spacing and typography */
            .dashboard-section {
                margin-bottom: 40px;
            }
            
            /* Better card hover effects */
            .kpi-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            }
            
            /* Responsive adjustments */
            @media (max-width: 768px) {
                .kpi-card {
                    margin-bottom: 16px;
                }
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# ============================================================================
# DATA PROCESSING FUNCTIONS
# ============================================================================

def process_uploaded_data(df):
    """
    Process uploaded CSV DataFrame and calculate all KPIs
    
    Args:
        df: pandas DataFrame with raw media data
    
    Returns:
        DataFrame with calculated KPIs: Total_Revenue, ROAS, ACoS, CTR, CPC
    """
    # Make a copy to avoid modifying original
    df = df.copy()
    
    # Handle column name variations - normalize to Total_Revenue
    if 'Total Revenue' in df.columns and 'Total_Revenue' not in df.columns:
        df['Total_Revenue'] = df['Total Revenue']
    elif 'Total_Revenue' not in df.columns:
        # Calculate Total_Revenue = Revenue + Sale Amount
        if 'Sale Amount' in df.columns and 'Revenue' in df.columns:
            df['Total_Revenue'] = df['Revenue'] + df['Sale Amount']
        elif 'Sale Amount' in df.columns:
            # If only Sale Amount exists, use it as Total_Revenue
            df['Total_Revenue'] = df['Sale Amount']
        elif 'Revenue' in df.columns:
            df['Total_Revenue'] = df['Revenue']
        else:
            raise ValueError("Missing required columns: Revenue, Sale Amount, or Total Revenue")
    
    # Calculate ROAS = Total_Revenue / Cost
    df['ROAS'] = np.where(df['Cost'] != 0, 
                          df['Total_Revenue'] / df['Cost'], 
                          np.nan)
    
    # Calculate ACoS = Cost / Total_Revenue
    df['ACoS'] = np.where(df['Total_Revenue'] != 0, 
                          df['Cost'] / df['Total_Revenue'], 
                          np.nan)
    
    # Calculate CTR = Clicks / Impressions (if not already present)
    if 'CTR' not in df.columns or df['CTR'].isna().any():
        df['CTR'] = np.where(df['Impressions'] != 0, 
                             df['Clicks'] / df['Impressions'], 
                             np.nan)
    
    # Calculate CPC = Cost / Clicks (if not already present)
    if 'CPC' not in df.columns or df['CPC'].isna().any():
        df['CPC'] = np.where(df['Clicks'] != 0, 
                             df['Cost'] / df['Clicks'], 
                             np.nan)
    
    # Ensure Month is in proper format for sorting
    if 'Month' in df.columns:
        # Handle month names (e.g., "August", "July") or date strings
        month_mapping = {
            'January': '01', 'February': '02', 'March': '03', 'April': '04',
            'May': '05', 'June': '06', 'July': '07', 'August': '08',
            'September': '09', 'October': '10', 'November': '11', 'December': '12'
        }
        
        # Store original Month column as string
        month_original = df['Month'].astype(str)
        month_list = []
        
        # Process each month value
        for month_val in month_original:
            month_str = str(month_val).strip()
            # Check if it's a month name
            mapped = False
            for month_name, month_num in month_mapping.items():
                if month_name.lower() in month_str.lower():
                    month_list.append(f"2024-{month_num}")
                    mapped = True
                    break
            if not mapped:
                # Try to parse as date
                try:
                    parsed = pd.to_datetime(month_str, errors='coerce')
                    if pd.notna(parsed):
                        month_list.append(parsed.strftime('%Y-%m'))
                    else:
                        # Keep original if can't parse
                        month_list.append(month_str)
                except:
                    # Keep original if error
                    month_list.append(month_str)
        
        # Assign processed months
        df['Month'] = month_list
        # Remove any invalid values
        df = df[df['Month'].notna()]
        df = df.sort_values('Month')
    
    return df

def aggregate_by_adgroup_month(df):
    """
    Aggregate data at Ad Group x Month level
    
    Returns:
        DataFrame aggregated by Ad Group and Month with all KPIs
    """
    agg_dict = {
        'Impressions': 'sum',
        'Clicks': 'sum',
        'Conversions': 'sum' if 'Conversions' in df.columns else 'sum',
        'Cost': 'sum',
        'Total_Revenue': 'sum',
        'P&L': 'sum' if 'P&L' in df.columns else 'sum',
        'ROAS': 'mean',
        'ACoS': 'mean',
        'CTR': 'mean',
        'CPC': 'mean'
    }
    
    # Filter to only columns that exist
    agg_dict = {k: v for k, v in agg_dict.items() if k in df.columns}
    
    aggregated = df.groupby(['Ad Group', 'Month']).agg(agg_dict).reset_index()
    
    # Recalculate weighted metrics at aggregated level
    aggregated['CTR'] = np.where(aggregated['Impressions'] != 0,
                                  aggregated['Clicks'] / aggregated['Impressions'],
                                  np.nan)
    aggregated['CPC'] = np.where(aggregated['Clicks'] != 0,
                                  aggregated['Cost'] / aggregated['Clicks'],
                                  np.nan)
    aggregated['ROAS'] = np.where(aggregated['Cost'] != 0,
                                   aggregated['Total_Revenue'] / aggregated['Cost'],
                                   np.nan)
    aggregated['ACoS'] = np.where(aggregated['Total_Revenue'] != 0,
                                   aggregated['Cost'] / aggregated['Total_Revenue'],
                                   np.nan)
    
    return aggregated

# ============================================================================
# CHART CREATION FUNCTIONS
# ============================================================================

def create_time_series_chart(df, selected_months=None, selected_adgroups=None):
    """
    Create time-series chart showing Revenue and Cost by Month
    
    Args:
        df: DataFrame with data
        selected_months: List of months to filter (None = all)
        selected_adgroups: List of ad groups to filter (None = all)
    
    Returns:
        Plotly figure object
    """
    # Apply filters
    filtered_df = df.copy()
    if selected_months and len(selected_months) > 0:
        filtered_df = filtered_df[filtered_df['Month'].isin(selected_months)]
    if selected_adgroups and len(selected_adgroups) > 0:
        filtered_df = filtered_df[filtered_df['Ad Group'].isin(selected_adgroups)]
    
    # Aggregate by month
    monthly_data = filtered_df.groupby('Month').agg({
        'Total_Revenue': 'sum',
        'Cost': 'sum',
        'Impressions': 'sum',
        'Clicks': 'sum'
    }).reset_index()
    
    # Ensure Month is sorted for proper plotting
    monthly_data = monthly_data.sort_values('Month')
    
    # Convert Month to datetime for proper time-series plotting
    # Handle both YYYY-MM format and other formats
    monthly_data['Month_dt'] = pd.to_datetime(monthly_data['Month'], format='%Y-%m', errors='coerce')
    # If conversion failed, try without format
    if monthly_data['Month_dt'].isna().any():
        monthly_data['Month_dt'] = pd.to_datetime(monthly_data['Month'], errors='coerce')
    
    # Remove any rows where Month conversion failed
    monthly_data = monthly_data[monthly_data['Month_dt'].notna()]
    
    if len(monthly_data) == 0:
        fig = go.Figure()
        fig.add_annotation(
            text="Unable to parse month data",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16, color='#64748b')
        )
        fig.update_layout(
            title=dict(text='<b>Revenue and Cost Over Time</b>', x=0.5),
            height=450
        )
        return fig
    
    fig = go.Figure()
    
    # Add Revenue line with smooth curve
    fig.add_trace(go.Scatter(
        x=monthly_data['Month_dt'],
        y=monthly_data['Total_Revenue'],
        mode='lines+markers',
        name='Revenue',
        line=dict(color='#10b981', width=3, shape='spline'),
        marker=dict(size=10, color='#10b981', line=dict(width=2, color='white')),
        hovertemplate='<b>Revenue</b><br>Month: %{x}<br>Amount: $%{y:,.0f}<extra></extra>',
        fill='tonexty' if len(monthly_data) > 0 else None
    ))
    
    # Add Cost line with smooth curve
    fig.add_trace(go.Scatter(
        x=monthly_data['Month_dt'],
        y=monthly_data['Cost'],
        mode='lines+markers',
        name='Cost',
        line=dict(color='#ef4444', width=3, shape='spline'),
        marker=dict(size=10, color='#ef4444', line=dict(width=2, color='white')),
        hovertemplate='<b>Cost</b><br>Month: %{x}<br>Amount: $%{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text='<b>Revenue and Cost Over Time</b>',
            x=0.5,
            font=dict(size=20, color='#1e293b')
        ),
        xaxis=dict(
            title=dict(text='<b>Month</b>', font=dict(size=14, color='#64748b')),
            tickfont=dict(size=12, color='#64748b'),
            gridcolor='#e2e8f0',
            showgrid=True
        ),
        yaxis=dict(
            title=dict(text='<b>Amount ($)</b>', font=dict(size=14, color='#64748b')),
            tickfont=dict(size=12, color='#64748b'),
            gridcolor='#e2e8f0',
            showgrid=True,
            tickformat='$,.0f'
        ),
        height=450,
        hovermode='x unified',
        plot_bgcolor='white',
        paper_bgcolor='white',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=12)
        ),
        margin=dict(l=60, r=20, t=80, b=60)
    )
    
    return fig

def create_roas_bar_chart(df, top_n=15, selected_months=None, selected_adgroups=None):
    """
    Create bar chart showing ROAS by Ad Group (top N)
    
    Args:
        df: DataFrame with Ad Group data
        top_n: Number of top ad groups to show
        selected_months: List of months to filter (None = all)
        selected_adgroups: List of ad groups to filter (None = all)
    
    Returns:
        Plotly figure object
    """
    # Apply filters
    filtered_df = df.copy()
    if selected_months and len(selected_months) > 0:
        filtered_df = filtered_df[filtered_df['Month'].isin(selected_months)]
    if selected_adgroups and len(selected_adgroups) > 0:
        filtered_df = filtered_df[filtered_df['Ad Group'].isin(selected_adgroups)]
    
    # Aggregate by Ad Group
    adgroup_data = filtered_df.groupby('Ad Group').agg({
        'ROAS': 'mean',
        'Total_Revenue': 'sum',
        'Cost': 'sum'
    }).reset_index()
    
    # Sort by ROAS and take top N
    adgroup_data = adgroup_data.nlargest(top_n, 'ROAS').sort_values('ROAS', ascending=True)
    
    # Create bar chart with professional styling
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=adgroup_data['ROAS'],
        y=adgroup_data['Ad Group'],
        orientation='h',
        marker=dict(
            color=adgroup_data['ROAS'],
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title=dict(text="ROAS", font=dict(size=12)))
        ),
        text=[f"{x:.2f}" for x in adgroup_data['ROAS']],
        textposition='outside',
        hovertemplate='<b>%{y}</b><br>ROAS: %{x:.2f}<br>Revenue: $%{customdata[0]:,.0f}<extra></extra>',
        customdata=adgroup_data[['Total_Revenue']]
    ))
    
    fig.update_layout(
        title=dict(
            text=f'<b>Top {top_n} Ad Groups by ROAS</b>',
            x=0.5,
            font=dict(size=20, color='#1e293b')
        ),
        xaxis=dict(
            title=dict(text='<b>ROAS</b>', font=dict(size=14, color='#64748b')),
            tickfont=dict(size=12, color='#64748b'),
            gridcolor='#e2e8f0',
            showgrid=True
        ),
        yaxis=dict(
            title='',
            tickfont=dict(size=11, color='#64748b')
        ),
        height=max(400, len(adgroup_data) * 30),
        plot_bgcolor='white',
        paper_bgcolor='white',
        margin=dict(l=200, r=60, t=80, b=60),
        showlegend=False
    )
    
    return fig

def create_adgroup_table(df, selected_months=None, selected_adgroups=None):
    """
    Create DataTable with Ad Group performance metrics
    
    Args:
        df: DataFrame with data
        selected_months: List of months to filter (None = all)
        selected_adgroups: List of ad groups to filter (None = all)
    
    Returns:
        Dash DataTable component
    """
    # Apply filters
    filtered_df = df.copy()
    if selected_months and len(selected_months) > 0:
        filtered_df = filtered_df[filtered_df['Month'].isin(selected_months)]
    if selected_adgroups and len(selected_adgroups) > 0:
        filtered_df = filtered_df[filtered_df['Ad Group'].isin(selected_adgroups)]
    
    # Aggregate by Ad Group
    adgroup_data = filtered_df.groupby('Ad Group').agg({
        'Impressions': 'sum',
        'Clicks': 'sum',
        'CTR': 'mean',
        'Conversions': 'sum' if 'Conversions' in df.columns else 'sum',
        'Cost': 'sum',
        'Total_Revenue': 'sum',
        'ROAS': 'mean',
        'ACoS': 'mean',
        'P&L': 'sum' if 'P&L' in df.columns else 'sum'
    }).reset_index()
    
    # Round numeric columns for display
    numeric_cols = ['CTR', 'ROAS', 'ACoS', 'CPC']
    for col in numeric_cols:
        if col in adgroup_data.columns:
            adgroup_data[col] = adgroup_data[col].round(4)
    
    # Format currency columns
    currency_cols = ['Cost', 'Total_Revenue', 'P&L']
    for col in currency_cols:
        if col in adgroup_data.columns:
            adgroup_data[col] = adgroup_data[col].round(2)
    
    # Create table with modern styling
    table = dash_table.DataTable(
        id='adgroup-table',
        columns=[
            {'name': 'Ad Group', 'id': 'Ad Group', 'type': 'text'},
            {'name': 'Impressions', 'id': 'Impressions', 'type': 'numeric', 'format': {'specifier': ',.0f'}},
            {'name': 'Clicks', 'id': 'Clicks', 'type': 'numeric', 'format': {'specifier': ',.0f'}},
            {'name': 'CTR', 'id': 'CTR', 'type': 'numeric', 'format': {'specifier': '.2%'}},
            {'name': 'Conversions', 'id': 'Conversions', 'type': 'numeric', 'format': {'specifier': ',.0f'}},
            {'name': 'Cost', 'id': 'Cost', 'type': 'numeric', 'format': {'specifier': '$,.2f'}},
            {'name': 'Total Revenue', 'id': 'Total_Revenue', 'type': 'numeric', 'format': {'specifier': '$,.2f'}},
            {'name': 'ROAS', 'id': 'ROAS', 'type': 'numeric', 'format': {'specifier': '.2f'}},
            {'name': 'ACoS', 'id': 'ACoS', 'type': 'numeric', 'format': {'specifier': '.2%'}},
            {'name': 'P&L', 'id': 'P&L', 'type': 'numeric', 'format': {'specifier': '$,.2f'}}
        ],
        data=adgroup_data.to_dict('records'),
        sort_action='native',
        filter_action='native',
        page_action='native',
        page_current=0,
        page_size=20,
        style_cell={
            'textAlign': 'left',
            'padding': '12px',
            'fontFamily': '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
            'fontSize': '13px',
            'border': 'none'
        },
        style_header={
            'backgroundColor': '#2563eb',
            'color': 'white',
            'fontWeight': '600',
            'textTransform': 'uppercase',
            'fontSize': '12px',
            'letterSpacing': '0.5px',
            'border': 'none'
        },
        style_data={
            'border': 'none',
            'backgroundColor': 'white'
        },
        style_data_conditional=[
            {
                'if': {'row_index': 'odd'},
                'backgroundColor': '#f8fafc'
            },
            {
                'if': {'filter_query': '{P&L} < 0'},
                'backgroundColor': '#fee2e2',
                'color': '#991b1b',
                'fontWeight': '500'
            },
            {
                'if': {'filter_query': '{ROAS} >= 3.0'},
                'backgroundColor': '#d1fae5',
                'color': '#065f46'
            },
            {
                'if': {'filter_query': '{ROAS} < 2.0 && {ROAS} >= 0'},
                'backgroundColor': '#fef3c7',
                'color': '#92400e'
            }
        ],
        style_cell_conditional=[
            {'if': {'column_id': 'Ad Group'}, 'textAlign': 'left', 'fontWeight': '500'},
            {'if': {'column_id': 'Cost'}, 'textAlign': 'right'},
            {'if': {'column_id': 'Total_Revenue'}, 'textAlign': 'right'},
            {'if': {'column_id': 'P&L'}, 'textAlign': 'right', 'fontWeight': '600'},
            {'if': {'column_id': 'ROAS'}, 'textAlign': 'right'},
            {'if': {'column_id': 'ACoS'}, 'textAlign': 'right'},
        ]
    )
    
    return table

# ============================================================================
# DASH APP LAYOUT
# ============================================================================
# 
# UI/UX Design Improvements:
# - Modern header with title and subtitle for professional appearance
# - Responsive grid layout using dbc.Container, dbc.Row, and dbc.Col
# - KPI cards arranged in 3-column grid (lg=4) with consistent styling
# - Charts displayed side-by-side on large screens (lg=6 each) with card headers
# - Performance table in full-width card with professional styling
# - Improved spacing, shadows, and hover effects for better visual hierarchy
# - Clean light theme with consistent color palette (blues/teals for primary)
# - All data processing and KPI logic remains unchanged
#

dash_app.layout = dbc.Container([
    # Store component to persist DataFrame between callbacks
    dcc.Store(id='data-store'),
    dcc.Store(id='filter-store'),
    
    # Modern Header Navigation with Title and Subtitle
    html.Div([
        dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.H2([
                        html.I(className="fas fa-chart-line me-3"),
                        "E-commerce Media Performance Dashboard"
                    ], className="mb-2", style={'color': 'white', 'fontWeight': '700', 'fontSize': '28px'}),
                    html.P("Ad Group-Level Media Analytics", 
                          className="mb-0", 
                          style={'color': 'rgba(255, 255, 255, 0.9)', 'fontSize': '16px', 'fontWeight': '400'})
                ], width=12)
            ])
        ], fluid=True, style={'padding': '24px 15px'})
    ], className="header-nav"),
    
    # Main Content Container with improved spacing
    dbc.Container([
        # Upload Section - Separated with visual divider
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H5([
                            html.I(className="fas fa-upload me-2", style={'color': '#2563eb'}),
                            "Data Upload"
                        ], className="mb-3", style={'color': '#1e293b', 'fontWeight': '600', 'fontSize': '20px'}),
                        html.P("Upload a CSV file or load the default dataset", 
                              className="text-muted mb-4", 
                              style={'fontSize': '14px'}),
                        dcc.Upload(
                            id='upload-data',
                            children=html.Div([
                                html.I(className="fas fa-cloud-upload-alt me-2", style={'fontSize': '24px', 'color': '#64748b'}),
                                html.Div([
                                    'Drag and Drop CSV File or ',
                                    html.A('Click to Select', 
                                          style={'color': '#2563eb', 'textDecoration': 'underline', 'fontWeight': '500'})
                                ], style={'marginTop': '8px'})
                            ], style={'display': 'flex', 'flexDirection': 'column', 'alignItems': 'center', 'justifyContent': 'center', 'height': '100%'}),
                            style={
                                'width': '100%',
                                'height': '100px',
                                'borderWidth': '2px',
                                'borderStyle': 'dashed',
                                'borderRadius': '10px',
                                'textAlign': 'center',
                                'margin': '10px 0',
                                'cursor': 'pointer',
                                'backgroundColor': '#f8fafc',
                                'borderColor': '#cbd5e1',
                                'transition': 'all 0.3s ease',
                                'fontSize': '15px',
                                'color': '#64748b',
                                'padding': '20px'
                            },
                            multiple=False
                        ),
                        html.Div([
                            dbc.Button([
                                html.I(className="fas fa-database me-2"),
                                "Load Default Dataset"
                            ], 
                            id="load-default-btn", 
                            color="primary", 
                            className="mt-3", 
                            size="md",
                            style={'borderRadius': '8px', 'padding': '10px 24px', 'fontWeight': '500'})
                        ], className="text-center"),
                        html.Div(id='upload-status', className="mt-3")
                    ], style={'padding': '24px'})
                ], style={'borderRadius': '12px', 'boxShadow': 'var(--card-shadow)', 'border': 'none', 'marginBottom': '30px'})
            ], width=12)
        ], className="mb-4"),
        
        # Filters Section (hidden until data loaded)
        html.Div(id='filters-section', style={'display': 'none', 'marginBottom': '30px'}),
        
        # Dashboard Content (shown only when data is loaded)
        html.Div(id='dashboard-content')
    ], fluid=True, style={'padding': '30px 15px', 'maxWidth': '1400px'})
    
], fluid=True, style={'padding': '0', 'maxWidth': '100%'})

# ============================================================================
# DASH CALLBACKS
# ============================================================================

@dash_app.callback(
    [Output('data-store', 'data'),
     Output('upload-status', 'children')],
    [Input('upload-data', 'contents'),
     Input('load-default-btn', 'n_clicks')],
    [State('upload-data', 'filename')]
)
def load_data(contents, n_clicks, filename):
    """
    Handle file upload or default dataset loading
    Stores processed DataFrame in dcc.Store component
    """
    ctx = dash.callback_context
    
    if not ctx.triggered:
        # Initial load - try to load default dataset
        default_file = os.path.join(os.path.dirname(__file__), 'media_dashboard_dataset.csv')
        if os.path.exists(default_file):
            try:
                df = pd.read_csv(default_file)
                df = process_uploaded_data(df)
                return df.to_dict('records'), dbc.Alert(
                    "Default dataset loaded successfully!", 
                    color="success"
                )
            except Exception as e:
                return None, dbc.Alert(
                    f"Error loading default dataset: {str(e)}", 
                    color="warning"
                )
        return None, html.Div()
    
    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    # Handle default dataset button click
    if trigger_id == 'load-default-btn':
        default_file = os.path.join(os.path.dirname(__file__), 'media_dashboard_dataset.csv')
        if os.path.exists(default_file):
            try:
                df = pd.read_csv(default_file)
                df = process_uploaded_data(df)
                return df.to_dict('records'), dbc.Alert(
                    "Default dataset loaded successfully!", 
                    color="success"
                )
            except Exception as e:
                return None, dbc.Alert(
                    f"Error loading default dataset: {str(e)}", 
                    color="danger"
                )
        else:
            return None, dbc.Alert(
                "Default dataset not found. Please upload a CSV file.", 
                color="warning"
            )
    
    # Handle file upload
    if contents is None:
        return None, html.Div()
    
    try:
        # Parse uploaded file
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        
        # Read CSV
        df = pd.read_csv(io.StringIO(decoded.decode('utf-8')))
        
        # Process and calculate KPIs
        df = process_uploaded_data(df)
        
        return df.to_dict('records'), dbc.Alert(
            f"Successfully loaded: {filename}", 
            color="success"
        )
    
    except Exception as e:
        return None, dbc.Alert(
            f"Error processing file: {str(e)}", 
            color="danger"
        )

@dash_app.callback(
    [Output('dashboard-content', 'children'),
     Output('filters-section', 'children'),
     Output('filters-section', 'style')],
    [Input('data-store', 'data')]
)
def update_dashboard(data):
    """
    Update dashboard content when data is loaded
    Creates KPI cards, charts, and table with filters
    """
    if data is None or len(data) == 0:
        return html.Div([
            html.P("Please upload a CSV file or load the default dataset to view the dashboard.", 
                  style={'textAlign': 'center', 'color': '#7f8c8d', 'fontSize': '18px', 'marginTop': '40px'})
        ]), html.Div(), {'display': 'none'}
    
    try:
        # Convert stored data back to DataFrame
        df = pd.DataFrame(data)
        
        # Handle column name variations (Total Revenue vs Total_Revenue)
        if 'Total Revenue' in df.columns and 'Total_Revenue' not in df.columns:
            df['Total_Revenue'] = df['Total Revenue']
        elif 'Total_Revenue' not in df.columns:
            # Calculate if not present
            if 'Revenue' in df.columns:
                sale_amount = df['Sale Amount'] if 'Sale Amount' in df.columns else 0
                df['Total_Revenue'] = df['Revenue'] + sale_amount
        
        # Get unique values for filters
        unique_months = sorted(df['Month'].unique()) if 'Month' in df.columns else []
        unique_adgroups = sorted(df['Ad Group'].unique()) if 'Ad Group' in df.columns else []
        
        # Create filter dropdowns with improved styling
        filters = dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader([
                        html.H6([
                            html.I(className="fas fa-filter me-2", style={'color': '#2563eb'}),
                            "Filters"
                        ], className="mb-0", style={'color': '#1e293b', 'fontWeight': '600', 'fontSize': '16px'})
                    ], style={'backgroundColor': '#f8fafc', 'borderBottom': '2px solid #e2e8f0', 'padding': '16px 20px'}),
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                html.Label("Month", className="form-label", style={'fontWeight': '600', 'color': '#475569', 'fontSize': '14px', 'marginBottom': '8px'}),
                                dcc.Dropdown(
                                    id='month-filter',
                                    options=[{'label': m, 'value': m} for m in unique_months],
                                    value=unique_months,  # Default to all months
                                    multi=True,
                                    placeholder="Select months...",
                                    style={'fontSize': '14px'}
                                )
                            ], width=12, md=6, className="mb-3"),
                            dbc.Col([
                                html.Label("Ad Group", className="form-label", style={'fontWeight': '600', 'color': '#475569', 'fontSize': '14px', 'marginBottom': '8px'}),
                                dcc.Dropdown(
                                    id='adgroup-filter',
                                    options=[{'label': ag, 'value': ag} for ag in unique_adgroups],
                                    value=unique_adgroups,  # Default to all ad groups
                                    multi=True,
                                    placeholder="Select ad groups...",
                                    style={'fontSize': '14px'}
                                )
                            ], width=12, md=6, className="mb-3")
                        ])
                    ], style={'padding': '20px'})
                ], style={'borderRadius': '12px', 'boxShadow': 'var(--card-shadow)', 'border': 'none'})
            ], width=12)
        ])
        
        # For initial load, use all data (filters will be applied by the filter callback)
        filtered_df = df.copy()
        
        # Calculate KPI values
        total_impressions = filtered_df['Impressions'].sum()
        total_clicks = filtered_df['Clicks'].sum()
        total_conversions = filtered_df['Conversions'].sum() if 'Conversions' in filtered_df.columns else 0
        total_cost = filtered_df['Cost'].sum()
        total_revenue = filtered_df['Total_Revenue'].sum()
        avg_roas = filtered_df['ROAS'].mean() if 'ROAS' in filtered_df.columns else 0
        avg_acos = filtered_df['ACoS'].mean() if 'ACoS' in filtered_df.columns else 0
        
        # Create modern KPI Cards with improved styling and layout
        # Using a 3-column grid on large screens (lg=4), 2 columns on medium (md=6), 1 column on small
        kpi_cards = dbc.Row([
            # Total Impressions
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.Div([
                                html.I(className="fas fa-eye fa-2x", style={'color': '#3b82f6', 'marginBottom': '12px'}),
                            ], style={'textAlign': 'center', 'marginBottom': '8px'}),
                            html.H6("Total Impressions", 
                                  className="text-muted mb-2", 
                                  style={'fontSize': '11px', 'textTransform': 'uppercase', 'letterSpacing': '1px', 'fontWeight': '600'}),
                            html.H3(f"{total_impressions:,.0f}", 
                                  style={'color': '#1e40af', 'fontWeight': '700', 'marginBottom': '0', 'fontSize': '28px'})
                        ], style={'textAlign': 'center', 'padding': '8px'})
                    ], style={'padding': '24px 16px'})
                ], className="kpi-card", style={'border': 'none', 'height': '100%'})
            ], width=12, md=6, lg=4, className="mb-3"),
            
            # Total Clicks
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.Div([
                                html.I(className="fas fa-mouse-pointer fa-2x", style={'color': '#3b82f6', 'marginBottom': '12px'}),
                            ], style={'textAlign': 'center', 'marginBottom': '8px'}),
                            html.H6("Total Clicks", 
                                  className="text-muted mb-2", 
                                  style={'fontSize': '11px', 'textTransform': 'uppercase', 'letterSpacing': '1px', 'fontWeight': '600'}),
                            html.H3(f"{total_clicks:,.0f}", 
                                  style={'color': '#1e40af', 'fontWeight': '700', 'marginBottom': '0', 'fontSize': '28px'})
                        ], style={'textAlign': 'center', 'padding': '8px'})
                    ], style={'padding': '24px 16px'})
                ], className="kpi-card", style={'border': 'none', 'height': '100%'})
            ], width=12, md=6, lg=4, className="mb-3"),
            
            # Total Conversions
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.Div([
                                html.I(className="fas fa-check-circle fa-2x", style={'color': '#10b981', 'marginBottom': '12px'}),
                            ], style={'textAlign': 'center', 'marginBottom': '8px'}),
                            html.H6("Total Conversions", 
                                  className="text-muted mb-2", 
                                  style={'fontSize': '11px', 'textTransform': 'uppercase', 'letterSpacing': '1px', 'fontWeight': '600'}),
                            html.H3(f"{total_conversions:,.0f}", 
                                  style={'color': '#059669', 'fontWeight': '700', 'marginBottom': '0', 'fontSize': '28px'})
                        ], style={'textAlign': 'center', 'padding': '8px'})
                    ], style={'padding': '24px 16px'})
                ], className="kpi-card", style={'border': 'none', 'height': '100%'})
            ], width=12, md=6, lg=4, className="mb-3"),
            
            # Total Cost
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.Div([
                                html.I(className="fas fa-dollar-sign fa-2x", style={'color': '#ef4444', 'marginBottom': '12px'}),
                            ], style={'textAlign': 'center', 'marginBottom': '8px'}),
                            html.H6("Total Cost", 
                                  className="text-muted mb-2", 
                                  style={'fontSize': '11px', 'textTransform': 'uppercase', 'letterSpacing': '1px', 'fontWeight': '600'}),
                            html.H3(f"${total_cost:,.0f}", 
                                  style={'color': '#dc2626', 'fontWeight': '700', 'marginBottom': '0', 'fontSize': '28px'})
                        ], style={'textAlign': 'center', 'padding': '8px'})
                    ], style={'padding': '24px 16px'})
                ], className="kpi-card", style={'border': 'none', 'height': '100%'})
            ], width=12, md=6, lg=4, className="mb-3"),
            
            # Total Revenue
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.Div([
                                html.I(className="fas fa-money-bill-wave fa-2x", style={'color': '#10b981', 'marginBottom': '12px'}),
                            ], style={'textAlign': 'center', 'marginBottom': '8px'}),
                            html.H6("Total Revenue", 
                                  className="text-muted mb-2", 
                                  style={'fontSize': '11px', 'textTransform': 'uppercase', 'letterSpacing': '1px', 'fontWeight': '600'}),
                            html.H3(f"${total_revenue:,.0f}", 
                                  style={'color': '#059669', 'fontWeight': '700', 'marginBottom': '0', 'fontSize': '28px'})
                        ], style={'textAlign': 'center', 'padding': '8px'})
                    ], style={'padding': '24px 16px'})
                ], className="kpi-card", style={'border': 'none', 'height': '100%'})
            ], width=12, md=6, lg=4, className="mb-3"),
            
            # Avg ROAS
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.Div([
                                html.I(className="fas fa-chart-line fa-2x", style={'color': '#0ea5e9', 'marginBottom': '12px'}),
                            ], style={'textAlign': 'center', 'marginBottom': '8px'}),
                            html.H6("Avg ROAS", 
                                  className="text-muted mb-2", 
                                  style={'fontSize': '11px', 'textTransform': 'uppercase', 'letterSpacing': '1px', 'fontWeight': '600'}),
                            html.H3(f"{avg_roas:.2f}", 
                                  style={'color': '#0284c7', 'fontWeight': '700', 'marginBottom': '0', 'fontSize': '28px'})
                        ], style={'textAlign': 'center', 'padding': '8px'})
                    ], style={'padding': '24px 16px'})
                ], className="kpi-card", style={'border': 'none', 'height': '100%'})
            ], width=12, md=6, lg=4, className="mb-3"),
            
            # Avg ACoS
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div([
                            html.Div([
                                html.I(className="fas fa-percentage fa-2x", style={'color': '#f59e0b', 'marginBottom': '12px'}),
                            ], style={'textAlign': 'center', 'marginBottom': '8px'}),
                            html.H6("Avg ACoS", 
                                  className="text-muted mb-2", 
                                  style={'fontSize': '11px', 'textTransform': 'uppercase', 'letterSpacing': '1px', 'fontWeight': '600'}),
                            html.H3(f"{avg_acos:.2%}", 
                                  style={'color': '#d97706', 'fontWeight': '700', 'marginBottom': '0', 'fontSize': '28px'})
                        ], style={'textAlign': 'center', 'padding': '8px'})
                    ], style={'padding': '24px 16px'})
                ], className="kpi-card", style={'border': 'none', 'height': '100%'})
            ], width=12, md=6, lg=4, className="mb-3")
        ], className="g-3")
        
        # Create charts (no filters applied initially - all data shown)
        time_series_fig = create_time_series_chart(filtered_df, None, None)
        roas_bar_fig = create_roas_bar_chart(filtered_df, top_n=15, selected_months=None, selected_adgroups=None)
        adgroup_table = create_adgroup_table(filtered_df, None, None)
        
        # Build dashboard content with improved layout
        dashboard_content = html.Div([
            # KPI Cards Section - Professional Grid Layout
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.H4([
                            html.I(className="fas fa-tachometer-alt me-2", style={'color': '#2563eb'}),
                            "Key Performance Indicators"
                        ], className="mb-4", style={'color': '#1e293b', 'fontWeight': '600', 'fontSize': '22px'})
                    ])
                ], width=12)
            ], className="mb-3"),
            
            # KPI Cards Grid - 3 columns on large screens, 2 on medium, 1 on small
            kpi_cards,
            
            # Charts Section - Side by Side Layout
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.H5([
                                html.I(className="fas fa-chart-line me-2", style={'color': '#2563eb'}),
                                "Revenue and Cost Over Time"
                            ], className="mb-0", style={'color': '#1e293b', 'fontWeight': '600', 'fontSize': '18px'})
                        ], style={'backgroundColor': '#f8fafc', 'borderBottom': '2px solid #e2e8f0', 'padding': '16px 20px'}),
                        dbc.CardBody([
                            dcc.Graph(
                                figure=time_series_fig, 
                                config={'displayModeBar': True, 'displaylogo': False, 'modeBarButtonsToRemove': ['lasso2d', 'select2d']}
                            )
                        ], style={'padding': '20px'})
                    ], className="mb-4", style={'borderRadius': '12px', 'boxShadow': 'var(--card-shadow)', 'border': 'none'})
                ], width=12, lg=6, className="mb-4"),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.H5([
                                html.I(className="fas fa-chart-bar me-2", style={'color': '#2563eb'}),
                                f"Top {15} Ad Groups by ROAS"
                            ], className="mb-0", style={'color': '#1e293b', 'fontWeight': '600', 'fontSize': '18px'})
                        ], style={'backgroundColor': '#f8fafc', 'borderBottom': '2px solid #e2e8f0', 'padding': '16px 20px'}),
                        dbc.CardBody([
                            dcc.Graph(
                                figure=roas_bar_fig, 
                                config={'displayModeBar': True, 'displaylogo': False, 'modeBarButtonsToRemove': ['lasso2d', 'select2d']}
                            )
                        ], style={'padding': '20px'})
                    ], className="mb-4", style={'borderRadius': '12px', 'boxShadow': 'var(--card-shadow)', 'border': 'none'})
                ], width=12, lg=6, className="mb-4")
            ], className="mb-4"),
            
            # Table Section - Full Width with Professional Styling
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader([
                            html.H5([
                                html.I(className="fas fa-table me-2", style={'color': '#2563eb'}),
                                "Ad Group Performance Summary"
                            ], className="mb-0", style={'color': '#1e293b', 'fontWeight': '600', 'fontSize': '18px'})
                        ], style={'backgroundColor': '#f8fafc', 'borderBottom': '2px solid #e2e8f0', 'padding': '16px 20px'}),
                        dbc.CardBody([
                            html.Div(adgroup_table, style={'overflowX': 'auto'})
                        ], style={'padding': '20px'})
                    ], style={'borderRadius': '12px', 'boxShadow': 'var(--card-shadow)', 'border': 'none'})
                ], width=12)
            ], className="mb-4")
        ])
        
        return dashboard_content, filters, {'display': 'block', 'marginBottom': '30px'}
    
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback.print_exc()
        return html.Div([
            dbc.Alert([
                html.H5("Error loading dashboard"),
                html.P(f"Error: {error_msg}"),
                html.P("Please check the console for details.")
            ], color="danger")
        ]), html.Div(), {'display': 'none'}

# ============================================================================
# RUN APPLICATION
# ============================================================================

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 8050))
    host = os.environ.get('HOST', '0.0.0.0')
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    print("\n" + "="*60)
    print("E-commerce Media Performance Dashboard")
    print("="*60)
    print(f"Server running at: http://{host}:{port}")
    print("Press Ctrl+C to stop the server")
    print("="*60 + "\n")
    dash_app.run(debug=debug, host=host, port=port)
