#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化看板模块

功能：生成交互式 HTML 看板
"""

import logging
from pathlib import Path
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)


class DashboardGenerator:
    """可视化看板生成器"""

    def __init__(self, output_dir="data/output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_dashboard(self, processed_data):
        """生成交互式 HTML 看板"""
        logger.info("生成可视化看板...")

        sales_data = processed_data.get('sales')
        delivery_data = processed_data.get('delivery')

        if sales_data is None or delivery_data is None:
            logger.error("缺少数据，无法生成看板")
            return None

        # 生成 HTML 内容
        html_content = self._create_html_content(sales_data, delivery_data)

        # 保存 HTML 文件
        today = datetime.now().strftime('%Y%m%d')
        filename = f"dashboard_{today}.html"
        filepath = self.output_dir / filename

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        logger.info(f"看板已保存: {filepath}")
        return filepath

    def _create_html_content(self, sales_data, delivery_data):
        """创建 HTML 内容"""
        # 按大区汇总数据
        sales_by_region = sales_data.groupby('region')['quantity'].sum().reset_index()
        delivery_by_region = delivery_data.groupby('region')['quantity'].sum().reset_index()

        # 准备图表数据
        regions = sales_by_region['region'].tolist()
        sales_values = sales_by_region['quantity'].tolist()
        delivery_values = delivery_by_region['quantity'].tolist()

        html = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>数据板块可视化看板</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
        }}
        .header h1 {{
            color: #333;
            margin-bottom: 10px;
        }}
        .header .date {{
            color: #666;
            font-size: 14px;
        }}
        .dashboard-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 20px;
            margin-bottom: 20px;
        }}
        .card {{
            background: white;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .card h3 {{
            margin-top: 0;
            color: #333;
            border-bottom: 2px solid #4472C4;
            padding-bottom: 10px;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin-top: 15px;
        }}
        .kpi-card {{
            background: #f8f9fa;
            border-radius: 6px;
            padding: 15px;
            text-align: center;
        }}
        .kpi-value {{
            font-size: 24px;
            font-weight: bold;
            color: #4472C4;
        }}
        .kpi-label {{
            font-size: 12px;
            color: #666;
            margin-top: 5px;
        }}
        .chart-container {{
            height: 300px;
        }}
        .table-container {{
            overflow-x: auto;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }}
        th, td {{
            padding: 10px;
            text-align: center;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background-color: #4472C4;
            color: white;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>数据板块可视化看板</h1>
            <div class="date">更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
        </div>

        <div class="dashboard-grid">
            <div class="card">
                <h3>出货量统计（按大区）</h3>
                <div id="sales-chart" class="chart-container"></div>
            </div>
            <div class="card">
                <h3>提货量统计（按大区）</h3>
                <div id="delivery-chart" class="chart-container"></div>
            </div>
        </div>

        <div class="card">
            <h3>数据汇总表</h3>
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>大区</th>
                            <th>出货量(吨)</th>
                            <th>提货量(吨)</th>
                            <th>出货-提货差</th>
                        </tr>
                    </thead>
                    <tbody>
        """

        # 添加表格数据
        for i, region in enumerate(regions):
            sales_val = sales_values[i] if i < len(sales_values) else 0
            delivery_val = delivery_values[i] if i < len(delivery_values) else 0
            diff = sales_val - delivery_val

            html += f"""
                        <tr>
                            <td>{region}</td>
                            <td>{sales_val:.2f}</td>
                            <td>{delivery_val:.2f}</td>
                            <td>{diff:.2f}</td>
                        </tr>
            """

        html += """
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <script>
        // 出货量图表
        var salesData = {{
            x: {regions},
            y: {sales_values},
            type: 'bar',
            marker: {{
                color: '#4472C4'
            }},
            name: '出货量'
        }};

        var salesLayout = {{
            title: '出货量（吨）',
            yaxis: {{ title: '吨位' }},
            margin: {{ t: 30, b: 40, l: 60, r: 20 }}
        }};

        Plotly.newPlot('sales-chart', [salesData], salesLayout);

        // 提货量图表
        var deliveryData = {{
            x: {regions},
            y: {delivery_values},
            type: 'bar',
            marker: {{
                color: '#ED7D31'
            }},
            name: '提货量'
        }};

        var deliveryLayout = {{
            title: '提货量（吨）',
            yaxis: {{ title: '吨位' }},
            margin: {{ t: 30, b: 40, l: 60, r: 20 }}
        }};

        Plotly.newPlot('delivery-chart', [deliveryData], deliveryLayout);
    </script>
</body>
</html>
        """

        return html


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)

    # 模拟处理后的数据
    processed_data = {
        'sales': pd.DataFrame({
            'date': pd.to_datetime(['2024-01-01', '2024-01-02']),
            'region': ['佛山大区一', '佛山大区二'],
            'office': ['办事处1', '办事处2'],
            'product': ['产品A', '产品B'],
            'quantity': [10.5, 20.3]
        }),
        'delivery': pd.DataFrame({
            'date': pd.to_datetime(['2024-01-01', '2024-01-02']),
            'region': ['佛山大区一', '佛山大区二'],
            'office': ['办事处1', '办事处2'],
            'product': ['产品A', '产品B'],
            'quantity': [8.5, 15.2]
        })
    }

    dashboard = DashboardGenerator()
    filepath = dashboard.generate_dashboard(processed_data)
    print(f"看板已生成: {filepath}")
