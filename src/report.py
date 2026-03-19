#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报表生成模块

功能：生成日报表、周报表、月报表
"""

import logging
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

logger = logging.getLogger(__name__)


class ReportGenerator:
    """报表生成器"""

    def __init__(self, output_dir="data/output", template_dir="templates"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.template_dir = Path(template_dir)
        self.template_dir.mkdir(parents=True, exist_ok=True)

    def generate_daily_report(self, processed_data):
        """生成日报表"""
        logger.info("生成日报表...")

        sales_data = processed_data.get('sales')
        delivery_data = processed_data.get('delivery')
        target_data = processed_data.get('target')

        if sales_data is None or delivery_data is None:
            logger.error("缺少销售或提货数据，无法生成日报表")
            return None

        # 获取今天的数据
        today = datetime.now().date()
        today_sales = sales_data[sales_data['date'].dt.date == today].copy()
        today_delivery = delivery_data[delivery_data['date'].dt.date == today].copy()

        # 按大区汇总
        sales_by_region = today_sales.groupby('region')['quantity'].sum().reset_index()
        sales_by_region.columns = ['大区', '出货量(吨)']

        delivery_by_region = today_delivery.groupby('region')['quantity'].sum().reset_index()
        delivery_by_region.columns = ['大区', '提货量(吨)']

        # 合并出货和提货数据
        report_df = pd.merge(sales_by_region, delivery_by_region, on='大区', how='outer').fillna(0)

        # 添加目标数据（如果有）
        if target_data is not None:
            target_by_region = target_data.groupby('region')['target_quantity'].sum().reset_index()
            target_by_region.columns = ['大区', '目标出货量(吨)']
            report_df = pd.merge(report_df, target_by_region, on='大区', how='left').fillna(0)

            # 计算完成率
            if '目标出货量(吨)' in report_df.columns:
                report_df['完成率(%)'] = (report_df['出货量(吨)'] / report_df['目标出货量(吨)'] * 100).round(2)

        # 计算核心餐饮产品数据
        if 'is_catering' in sales_data.columns:
            catering_sales = today_sales[today_sales['is_catering'] == True]
            catering_by_region = catering_sales.groupby('region')['quantity'].sum().reset_index()
            catering_by_region.columns = ['大区', '餐饮出货量(吨)']
            report_df = pd.merge(report_df, catering_by_region, on='大区', how='left').fillna(0)

        # 添加日期
        report_df['日期'] = today.strftime('%Y-%m-%d')

        logger.info(f"日报表生成完成: {len(report_df)} 行")
        return report_df

    def generate_weekly_report(self, processed_data):
        """生成周报表"""
        logger.info("生成周报表...")

        sales_data = processed_data.get('sales')
        delivery_data = processed_data.get('delivery')
        target_data = processed_data.get('target')

        if sales_data is None or delivery_data is None:
            logger.error("缺少销售或提货数据，无法生成周报表")
            return None

        # 获取本周数据（周一到周日）
        today = datetime.now().date()
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)

        week_sales = sales_data[
            (sales_data['date'].dt.date >= start_of_week) &
            (sales_data['date'].dt.date <= end_of_week)
        ].copy()

        week_delivery = delivery_data[
            (delivery_data['date'].dt.date >= start_of_week) &
            (delivery_data['date'].dt.date <= end_of_week)
        ].copy()

        # 按大区汇总
        sales_by_region = week_sales.groupby('region')['quantity'].sum().reset_index()
        sales_by_region.columns = ['大区', '本周出货量(吨)']

        delivery_by_region = week_delivery.groupby('region')['quantity'].sum().reset_index()
        delivery_by_region.columns = ['大区', '本周提货量(吨)']

        # 合并数据
        report_df = pd.merge(sales_by_region, delivery_by_region, on='大区', how='outer').fillna(0)

        # 添加目标数据（按周目标计算，假设月目标/4）
        if target_data is not None:
            target_by_region = target_data.groupby('region')['target_quantity'].sum().reset_index()
            target_by_region.columns = ['大区', '月目标出货量(吨)']
            target_by_region['本周目标出货量(吨)'] = target_by_region['月目标出货量(吨)'] / 4
            report_df = pd.merge(report_df, target_by_region[['大区', '本周目标出货量(吨)']], on='大区', how='left').fillna(0)

            # 计算完成率
            if '本周目标出货量(吨)' in report_df.columns:
                report_df['本周完成率(%)'] = (report_df['本周出货量(吨)'] / report_df['本周目标出货量(吨)'] * 100).round(2)

        # 计算核心餐饮产品数据
        if 'is_catering' in sales_data.columns:
            catering_sales = week_sales[week_sales['is_catering'] == True]
            catering_by_region = catering_sales.groupby('region')['quantity'].sum().reset_index()
            catering_by_region.columns = ['大区', '本周餐饮出货量(吨)']
            report_df = pd.merge(report_df, catering_by_region, on='大区', how='left').fillna(0)

        # 添加日期范围
        report_df['日期范围'] = f"{start_of_week.strftime('%Y-%m-%d')} 至 {end_of_week.strftime('%Y-%m-%d')}"

        logger.info(f"周报表生成完成: {len(report_df)} 行")
        return report_df

    def generate_monthly_report(self, processed_data):
        """生成月报表"""
        logger.info("生成月报表...")

        sales_data = processed_data.get('sales')
        delivery_data = processed_data.get('delivery')
        target_data = processed_data.get('target')

        if sales_data is None or delivery_data is None:
            logger.error("缺少销售或提货数据，无法生成月报表")
            return None

        # 获取本月数据
        today = datetime.now()
        start_of_month = today.replace(day=1)
        if today.month == 12:
            end_of_month = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end_of_month = today.replace(month=today.month + 1, day=1) - timedelta(days=1)

        month_sales = sales_data[
            (sales_data['date'] >= start_of_month) &
            (sales_data['date'] <= end_of_month)
        ].copy()

        month_delivery = delivery_data[
            (delivery_data['date'] >= start_of_month) &
            (delivery_data['date'] <= end_of_month)
        ].copy()

        # 按大区汇总
        sales_by_region = month_sales.groupby('region')['quantity'].sum().reset_index()
        sales_by_region.columns = ['大区', '本月出货量(吨)']

        delivery_by_region = month_delivery.groupby('region')['quantity'].sum().reset_index()
        delivery_by_region.columns = ['大区', '本月提货量(吨)']

        # 合并数据
        report_df = pd.merge(sales_by_region, delivery_by_region, on='大区', how='outer').fillna(0)

        # 添加目标数据
        if target_data is not None:
            target_by_region = target_data.groupby('region')['target_quantity'].sum().reset_index()
            target_by_region.columns = ['大区', '月目标出货量(吨)']
            report_df = pd.merge(report_df, target_by_region, on='大区', how='left').fillna(0)

            # 计算完成率
            if '月目标出货量(吨)' in report_df.columns:
                report_df['本月完成率(%)'] = (report_df['本月出货量(吨)'] / report_df['月目标出货量(吨)'] * 100).round(2)

        # 计算核心餐饮产品数据
        if 'is_catering' in sales_data.columns:
            catering_sales = month_sales[month_sales['is_catering'] == True]
            catering_by_region = catering_sales.groupby('region')['quantity'].sum().reset_index()
            catering_by_region.columns = ['大区', '本月餐饮出货量(吨)']
            report_df = pd.merge(report_df, catering_by_region, on='大区', how='left').fillna(0)

        # 添加月份
        report_df['月份'] = today.strftime('%Y-%m')

        logger.info(f"月报表生成完成: {len(report_df)} 行")
        return report_df

    def save_report(self, report_df, report_type):
        """保存报表到 Excel 文件"""
        if report_df is None:
            return None

        # 生成文件名
        today = datetime.now().strftime('%Y%m%d')
        filename = f"{report_type}_{today}.xlsx"
        filepath = self.output_dir / filename

        # 保存到 Excel
        report_df.to_excel(filepath, index=False, engine='openpyxl')

        # 格式化 Excel
        self._format_excel(filepath)

        logger.info(f"报表已保存: {filepath}")
        return filepath

    def _format_excel(self, filepath):
        """格式化 Excel 文件"""
        try:
            wb = openpyxl.load_workbook(filepath)
            ws = wb.active

            # 设置列宽
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 30)
                ws.column_dimensions[column_letter].width = adjusted_width

            # 设置标题行样式
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(color="FFFFFF", bold=True)

            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center')

            # 设置数据行样式
            for row in ws.iter_rows(min_row=2):
                for cell in row:
                    cell.alignment = Alignment(horizontal='center', vertical='center')

            wb.save(filepath)

        except Exception as e:
            logger.warning(f"Excel 格式化失败: {str(e)}")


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
            'quantity': [10.5, 20.3],
            'is_catering': [True, False]
        }),
        'delivery': pd.DataFrame({
            'date': pd.to_datetime(['2024-01-01', '2024-01-02']),
            'region': ['佛山大区一', '佛山大区二'],
            'office': ['办事处1', '办事处2'],
            'product': ['产品A', '产品B'],
            'quantity': [8.5, 15.2]
        }),
        'target': pd.DataFrame({
            'region': ['佛山大区一', '佛山大区二'],
            'target_quantity': [100, 150]
        })
    }

    reporter = ReportGenerator()

    # 生成日报表
    daily_report = reporter.generate_daily_report(processed_data)
    if daily_report is not None:
        print("日报表:")
        print(daily_report)
        reporter.save_report(daily_report, "daily")
