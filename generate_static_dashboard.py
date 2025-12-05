"""
Script to generate a static HTML version of the dashboard for GitHub Pages
This creates a standalone HTML file with embedded data and Plotly.js charts
"""

import pandas as pd
import numpy as np
import json
import os

def process_data(df):
    """Process data similar to app.py"""
    df = df.copy()
    
    # Handle column name variations
    if 'Total Revenue' in df.columns and 'Total_Revenue' not in df.columns:
        df['Total_Revenue'] = df['Total Revenue']
    elif 'Total_Revenue' not in df.columns:
        if 'Sale Amount' in df.columns and 'Revenue' in df.columns:
            df['Total_Revenue'] = df['Revenue'] + df['Sale Amount']
        elif 'Sale Amount' in df.columns:
            # If only Sale Amount exists, use it as Total_Revenue
            df['Total_Revenue'] = df['Sale Amount']
        elif 'Revenue' in df.columns:
            df['Total_Revenue'] = df['Revenue']
        else:
            raise ValueError("Missing required columns: Revenue, Sale Amount, or Total Revenue")
    
    # Calculate KPIs
    df['ROAS'] = np.where(df['Cost'] != 0, 
                          df['Total_Revenue'] / df['Cost'], 
                          np.nan)
    df['ACoS'] = np.where(df['Total_Revenue'] != 0, 
                          df['Cost'] / df['Total_Revenue'], 
                          np.nan)
    if 'CTR' not in df.columns or df['CTR'].isna().any():
        df['CTR'] = np.where(df['Impressions'] != 0, 
                             df['Clicks'] / df['Impressions'], 
                             np.nan)
    if 'CPC' not in df.columns or df['CPC'].isna().any():
        df['CPC'] = np.where(df['Clicks'] != 0, 
                             df['Cost'] / df['Clicks'], 
                             np.nan)
    
    # Process months
    if 'Month' in df.columns:
        month_mapping = {
            'January': '01', 'February': '02', 'March': '03', 'April': '04',
            'May': '05', 'June': '06', 'July': '07', 'August': '08',
            'September': '09', 'October': '10', 'November': '11', 'December': '12'
        }
        month_original = df['Month'].astype(str)
        month_list = []
        for month_val in month_original:
            month_str = str(month_val).strip()
            mapped = False
            for month_name, month_num in month_mapping.items():
                if month_name.lower() in month_str.lower():
                    month_list.append(f"2024-{month_num}")
                    mapped = True
                    break
            if not mapped:
                try:
                    parsed = pd.to_datetime(month_str, errors='coerce')
                    if pd.notna(parsed):
                        month_list.append(parsed.strftime('%Y-%m'))
                    else:
                        month_list.append(month_str)
                except:
                    month_list.append(month_str)
        df['Month'] = month_list
        df = df[df['Month'].notna()]
        df = df.sort_values('Month')
    
    return df

def generate_static_html():
    """Generate static HTML dashboard"""
    
    # Load and process data
    csv_file = 'media_dashboard_dataset.csv'
    if not os.path.exists(csv_file):
        print(f"Error: {csv_file} not found!")
        return
    
    df = pd.read_csv(csv_file)
    df = process_data(df)
    
    # Calculate KPIs
    total_impressions = int(df['Impressions'].sum())
    total_clicks = int(df['Clicks'].sum())
    total_conversions = int(df['Conversions'].sum()) if 'Conversions' in df.columns else 0
    total_cost = float(df['Cost'].sum())
    total_revenue = float(df['Total_Revenue'].sum())
    avg_roas = float(df['ROAS'].mean()) if 'ROAS' in df.columns else 0
    avg_acos = float(df['ACoS'].mean()) if 'ACoS' in df.columns else 0
    
    # Aggregate by month for time series
    monthly_data = df.groupby('Month').agg({
        'Total_Revenue': 'sum',
        'Cost': 'sum',
        'Impressions': 'sum',
        'Clicks': 'sum'
    }).reset_index().sort_values('Month')
    
    # Top ad groups by ROAS
    adgroup_data = df.groupby('Ad Group').agg({
        'ROAS': 'mean',
        'Total_Revenue': 'sum',
        'Cost': 'sum'
    }).reset_index()
    top_adgroups = adgroup_data.nlargest(15, 'ROAS').sort_values('ROAS', ascending=True)
    
    # Ad group table data
    adgroup_table_data = df.groupby('Ad Group').agg({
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
    
    # Convert to JSON for JavaScript
    monthly_json = monthly_data.to_dict('records')
    top_adgroups_json = top_adgroups.to_dict('records')
    adgroup_table_json = adgroup_table_data.to_dict('records')
    
    # Generate HTML
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>E-commerce Media Performance Dashboard</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        :root {{
            --primary-color: #2563eb;
            --secondary-color: #0ea5e9;
            --success-color: #10b981;
            --danger-color: #ef4444;
            --warning-color: #f59e0b;
            --dark-bg: #1e293b;
            --light-bg: #f8fafc;
            --card-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            --card-hover-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        }}
        body {{
            background-color: var(--light-bg);
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        }}
        .kpi-card {{
            transition: transform 0.2s, box-shadow 0.2s;
            border-radius: 12px;
            box-shadow: var(--card-shadow);
            border: none;
            height: 100%;
        }}
        .kpi-card:hover {{
            transform: translateY(-4px);
            box-shadow: var(--card-hover-shadow);
        }}
        .header-nav {{
            background: linear-gradient(135deg, var(--primary-color) 0%, var(--secondary-color) 100%);
            color: white;
            padding: 24px 0;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            margin-bottom: 0;
        }}
        .chart-container {{
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: var(--card-shadow);
            margin-bottom: 24px;
        }}
        .table-container {{
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: var(--card-shadow);
            overflow-x: auto;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        thead {{
            background-color: #2563eb;
            color: white;
        }}
        th {{
            padding: 12px;
            text-align: left;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 12px;
            letter-spacing: 0.5px;
        }}
        td {{
            padding: 12px;
            border-bottom: 1px solid #e2e8f0;
        }}
        tbody tr:nth-child(odd) {{
            background-color: #f8fafc;
        }}
        tbody tr:hover {{
            background-color: #f1f5f9;
        }}
    </style>
</head>
<body>
    <!-- Header -->
    <div class="header-nav">
        <div class="container-fluid">
            <div class="row">
                <div class="col-12">
                    <h2 class="mb-2" style="color: white; font-weight: 700; font-size: 28px;">
                        <i class="fas fa-chart-line me-3"></i>
                        E-commerce Media Performance Dashboard
                    </h2>
                    <p class="mb-0" style="color: rgba(255, 255, 255, 0.9); font-size: 16px;">
                        Ad Group-Level Media Analytics
                    </p>
                </div>
            </div>
        </div>
    </div>

    <!-- Main Content -->
    <div class="container-fluid" style="padding: 30px 15px; max-width: 1400px;">
        <!-- KPI Cards -->
        <div class="row mb-4">
            <div class="col-12">
                <h4 class="mb-4" style="color: #1e293b; font-weight: 600; font-size: 22px;">
                    <i class="fas fa-tachometer-alt me-2" style="color: #2563eb;"></i>
                    Key Performance Indicators
                </h4>
            </div>
        </div>
        
        <div class="row g-3 mb-4">
            <div class="col-12 col-md-6 col-lg-4">
                <div class="card kpi-card">
                    <div class="card-body" style="padding: 24px 16px;">
                        <div style="text-align: center; padding: 8px;">
                            <i class="fas fa-eye fa-2x" style="color: #3b82f6; margin-bottom: 12px;"></i>
                            <h6 class="text-muted mb-2" style="font-size: 11px; text-transform: uppercase; letter-spacing: 1px; font-weight: 600;">Total Impressions</h6>
                            <h3 style="color: #1e40af; font-weight: 700; margin-bottom: 0; font-size: 28px;">{total_impressions:,}</h3>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-12 col-md-6 col-lg-4">
                <div class="card kpi-card">
                    <div class="card-body" style="padding: 24px 16px;">
                        <div style="text-align: center; padding: 8px;">
                            <i class="fas fa-mouse-pointer fa-2x" style="color: #3b82f6; margin-bottom: 12px;"></i>
                            <h6 class="text-muted mb-2" style="font-size: 11px; text-transform: uppercase; letter-spacing: 1px; font-weight: 600;">Total Clicks</h6>
                            <h3 style="color: #1e40af; font-weight: 700; margin-bottom: 0; font-size: 28px;">{total_clicks:,}</h3>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-12 col-md-6 col-lg-4">
                <div class="card kpi-card">
                    <div class="card-body" style="padding: 24px 16px;">
                        <div style="text-align: center; padding: 8px;">
                            <i class="fas fa-check-circle fa-2x" style="color: #10b981; margin-bottom: 12px;"></i>
                            <h6 class="text-muted mb-2" style="font-size: 11px; text-transform: uppercase; letter-spacing: 1px; font-weight: 600;">Total Conversions</h6>
                            <h3 style="color: #059669; font-weight: 700; margin-bottom: 0; font-size: 28px;">{total_conversions:,}</h3>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-12 col-md-6 col-lg-4">
                <div class="card kpi-card">
                    <div class="card-body" style="padding: 24px 16px;">
                        <div style="text-align: center; padding: 8px;">
                            <i class="fas fa-dollar-sign fa-2x" style="color: #ef4444; margin-bottom: 12px;"></i>
                            <h6 class="text-muted mb-2" style="font-size: 11px; text-transform: uppercase; letter-spacing: 1px; font-weight: 600;">Total Cost</h6>
                            <h3 style="color: #dc2626; font-weight: 700; margin-bottom: 0; font-size: 28px;">${total_cost:,.0f}</h3>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-12 col-md-6 col-lg-4">
                <div class="card kpi-card">
                    <div class="card-body" style="padding: 24px 16px;">
                        <div style="text-align: center; padding: 8px;">
                            <i class="fas fa-money-bill-wave fa-2x" style="color: #10b981; margin-bottom: 12px;"></i>
                            <h6 class="text-muted mb-2" style="font-size: 11px; text-transform: uppercase; letter-spacing: 1px; font-weight: 600;">Total Revenue</h6>
                            <h3 style="color: #059669; font-weight: 700; margin-bottom: 0; font-size: 28px;">${total_revenue:,.0f}</h3>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-12 col-md-6 col-lg-4">
                <div class="card kpi-card">
                    <div class="card-body" style="padding: 24px 16px;">
                        <div style="text-align: center; padding: 8px;">
                            <i class="fas fa-chart-line fa-2x" style="color: #0ea5e9; margin-bottom: 12px;"></i>
                            <h6 class="text-muted mb-2" style="font-size: 11px; text-transform: uppercase; letter-spacing: 1px; font-weight: 600;">Avg ROAS</h6>
                            <h3 style="color: #0284c7; font-weight: 700; margin-bottom: 0; font-size: 28px;">{avg_roas:.2f}</h3>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="col-12 col-md-6 col-lg-4">
                <div class="card kpi-card">
                    <div class="card-body" style="padding: 24px 16px;">
                        <div style="text-align: center; padding: 8px;">
                            <i class="fas fa-percentage fa-2x" style="color: #f59e0b; margin-bottom: 12px;"></i>
                            <h6 class="text-muted mb-2" style="font-size: 11px; text-transform: uppercase; letter-spacing: 1px; font-weight: 600;">Avg ACoS</h6>
                            <h3 style="color: #d97706; font-weight: 700; margin-bottom: 0; font-size: 28px;">{avg_acos:.2%}</h3>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Charts -->
        <div class="row mb-4">
            <div class="col-12 col-lg-6 mb-4">
                <div class="card" style="border-radius: 12px; box-shadow: var(--card-shadow); border: none;">
                    <div class="card-header" style="background-color: #f8fafc; border-bottom: 2px solid #e2e8f0; padding: 16px 20px;">
                        <h5 class="mb-0" style="color: #1e293b; font-weight: 600; font-size: 18px;">
                            <i class="fas fa-chart-line me-2" style="color: #2563eb;"></i>
                            Revenue and Cost Over Time
                        </h5>
                    </div>
                    <div class="card-body" style="padding: 20px;">
                        <div id="time-series-chart" style="height: 450px;"></div>
                    </div>
                </div>
            </div>
            
            <div class="col-12 col-lg-6 mb-4">
                <div class="card" style="border-radius: 12px; box-shadow: var(--card-shadow); border: none;">
                    <div class="card-header" style="background-color: #f8fafc; border-bottom: 2px solid #e2e8f0; padding: 16px 20px;">
                        <h5 class="mb-0" style="color: #1e293b; font-weight: 600; font-size: 18px;">
                            <i class="fas fa-chart-bar me-2" style="color: #2563eb;"></i>
                            Top 15 Ad Groups by ROAS
                        </h5>
                    </div>
                    <div class="card-body" style="padding: 20px;">
                        <div id="roas-chart" style="height: 450px;"></div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Table -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card" style="border-radius: 12px; box-shadow: var(--card-shadow); border: none;">
                    <div class="card-header" style="background-color: #f8fafc; border-bottom: 2px solid #e2e8f0; padding: 16px 20px;">
                        <h5 class="mb-0" style="color: #1e293b; font-weight: 600; font-size: 18px;">
                            <i class="fas fa-table me-2" style="color: #2563eb;"></i>
                            Ad Group Performance Summary
                        </h5>
                    </div>
                    <div class="card-body" style="padding: 20px;">
                        <div class="table-container">
                            <table id="adgroup-table">
                                <thead>
                                    <tr>
                                        <th>Ad Group</th>
                                        <th style="text-align: right;">Impressions</th>
                                        <th style="text-align: right;">Clicks</th>
                                        <th style="text-align: right;">CTR</th>
                                        <th style="text-align: right;">Conversions</th>
                                        <th style="text-align: right;">Cost</th>
                                        <th style="text-align: right;">Total Revenue</th>
                                        <th style="text-align: right;">ROAS</th>
                                        <th style="text-align: right;">ACoS</th>
                                        <th style="text-align: right;">P&L</th>
                                    </tr>
                                </thead>
                                <tbody id="table-body">
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Embedded data
        const monthlyData = {json.dumps(monthly_json)};
        const topAdgroups = {json.dumps(top_adgroups_json)};
        const adgroupTableData = {json.dumps(adgroup_table_json)};

        // Format currency
        function formatCurrency(value) {{
            return '$' + value.toLocaleString('en-US', {{minimumFractionDigits: 2, maximumFractionDigits: 2}});
        }}

        function formatNumber(value) {{
            return value.toLocaleString('en-US', {{minimumFractionDigits: 0, maximumFractionDigits: 0}});
        }}

        function formatPercent(value) {{
            return (value * 100).toFixed(2) + '%';
        }}

        // Create time series chart
        function createTimeSeriesChart() {{
            const months = monthlyData.map(d => d.Month);
            const revenue = monthlyData.map(d => d.Total_Revenue);
            const cost = monthlyData.map(d => d.Cost);

            const trace1 = {{
                x: months,
                y: revenue,
                type: 'scatter',
                mode: 'lines+markers',
                name: 'Revenue',
                line: {{color: '#10b981', width: 3, shape: 'spline'}},
                marker: {{size: 10, color: '#10b981', line: {{width: 2, color: 'white'}}}},
                hovertemplate: '<b>Revenue</b><br>Month: %{{x}}<br>Amount: $%{{y:,.0f}}<extra></extra>'
            }};

            const trace2 = {{
                x: months,
                y: cost,
                type: 'scatter',
                mode: 'lines+markers',
                name: 'Cost',
                line: {{color: '#ef4444', width: 3, shape: 'spline'}},
                marker: {{size: 10, color: '#ef4444', line: {{width: 2, color: 'white'}}}},
                hovertemplate: '<b>Cost</b><br>Month: %{{x}}<br>Amount: $%{{y:,.0f}}<extra></extra>'
            }};

            const layout = {{
                title: {{
                    text: '<b>Revenue and Cost Over Time</b>',
                    x: 0.5,
                    font: {{size: 20, color: '#1e293b'}}
                }},
                xaxis: {{
                    title: {{text: '<b>Month</b>', font: {{size: 14, color: '#64748b'}}}},
                    tickfont: {{size: 12, color: '#64748b'}},
                    gridcolor: '#e2e8f0',
                    showgrid: true
                }},
                yaxis: {{
                    title: {{text: '<b>Amount ($)</b>', font: {{size: 14, color: '#64748b'}}}},
                    tickfont: {{size: 12, color: '#64748b'}},
                    gridcolor: '#e2e8f0',
                    showgrid: true,
                    tickformat: '$,.0f'
                }},
                height: 450,
                hovermode: 'x unified',
                plot_bgcolor: 'white',
                paper_bgcolor: 'white',
                legend: {{
                    orientation: "h",
                    yanchor: "bottom",
                    y: 1.02,
                    xanchor: "right",
                    x: 1,
                    font: {{size: 12}}
                }},
                margin: {{l: 60, r: 20, t: 80, b: 60}}
            }};

            Plotly.newPlot('time-series-chart', [trace1, trace2], layout, {{displayModeBar: true, displaylogo: false}});
        }}

        // Create ROAS bar chart
        function createROASChart() {{
            const adgroups = topAdgroups.map(d => d['Ad Group']);
            const roas = topAdgroups.map(d => d.ROAS);
            const revenue = topAdgroups.map(d => d.Total_Revenue);

            const trace = {{
                x: roas,
                y: adgroups,
                type: 'bar',
                orientation: 'h',
                marker: {{
                    color: roas,
                    colorscale: 'Viridis',
                    showscale: true,
                    colorbar: {{title: {{text: "ROAS", font: {{size: 12}}}}}}
                }},
                text: roas.map(r => r.toFixed(2)),
                textposition: 'outside',
                hovertemplate: '<b>%{{y}}</b><br>ROAS: %{{x:.2f}}<br>Revenue: $%{{customdata:,.0f}}<extra></extra>',
                customdata: revenue
            }};

            const layout = {{
                title: {{
                    text: '<b>Top 15 Ad Groups by ROAS</b>',
                    x: 0.5,
                    font: {{size: 20, color: '#1e293b'}}
                }},
                xaxis: {{
                    title: {{text: '<b>ROAS</b>', font: {{size: 14, color: '#64748b'}}}},
                    tickfont: {{size: 12, color: '#64748b'}},
                    gridcolor: '#e2e8f0',
                    showgrid: true
                }},
                yaxis: {{
                    title: '',
                    tickfont: {{size: 11, color: '#64748b'}}
                }},
                height: Math.max(400, adgroups.length * 30),
                plot_bgcolor: 'white',
                paper_bgcolor: 'white',
                margin: {{l: 200, r: 60, t: 80, b: 60}},
                showlegend: false
            }};

            Plotly.newPlot('roas-chart', [trace], layout, {{displayModeBar: true, displaylogo: false}});
        }}

        // Populate table
        function populateTable() {{
            const tbody = document.getElementById('table-body');
            tbody.innerHTML = '';

            adgroupTableData.forEach(row => {{
                const tr = document.createElement('tr');
                
                // Color coding based on ROAS and P&L
                if (row['P&L'] < 0) {{
                    tr.style.backgroundColor = '#fee2e2';
                    tr.style.color = '#991b1b';
                    tr.style.fontWeight = '500';
                }} else if (row.ROAS >= 3.0) {{
                    tr.style.backgroundColor = '#d1fae5';
                    tr.style.color = '#065f46';
                }} else if (row.ROAS < 2.0 && row.ROAS >= 0) {{
                    tr.style.backgroundColor = '#fef3c7';
                    tr.style.color = '#92400e';
                }}

                tr.innerHTML = `
                    <td style="font-weight: 500;">${{row['Ad Group']}}</td>
                    <td style="text-align: right;">${{formatNumber(row.Impressions)}}</td>
                    <td style="text-align: right;">${{formatNumber(row.Clicks)}}</td>
                    <td style="text-align: right;">${{formatPercent(row.CTR)}}</td>
                    <td style="text-align: right;">${{formatNumber(row.Conversions)}}</td>
                    <td style="text-align: right;">${{formatCurrency(row.Cost)}}</td>
                    <td style="text-align: right;">${{formatCurrency(row.Total_Revenue)}}</td>
                    <td style="text-align: right;">${{row.ROAS.toFixed(2)}}</td>
                    <td style="text-align: right;">${{formatPercent(row.ACoS)}}</td>
                    <td style="text-align: right; font-weight: 600;">${{formatCurrency(row['P&L'])}}</td>
                `;
                tbody.appendChild(tr);
            }});
        }}

        // Initialize on page load
        window.addEventListener('DOMContentLoaded', function() {{
            createTimeSeriesChart();
            createROASChart();
            populateTable();
        }});
    </script>
</body>
</html>"""
    
    # Write to index.html
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print("✅ Static dashboard generated successfully!")
    print("📄 Created: index.html")
    print("🚀 Ready to deploy to GitHub Pages!")

if __name__ == '__main__':
    generate_static_html()

