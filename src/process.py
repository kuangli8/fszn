#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据处理模块

功能：清洗和处理提取的数据，计算 KPI 指标
"""

import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class DataProcessor:
    """数据处理器"""

    def __init__(self):
        pass

    def clean_sales_data(self, df):
        """清洗销售数据"""
        if df is None:
            return None

        # 复制数据避免修改原数据
        df = df.copy()

        # 标准化列名（统一为英文）
        column_mapping = {
            '日期': 'date',
            '日期时间': 'date',
            '大区': 'region',
            '区域': 'region',
            '办事处': 'office',
            '客户': 'customer',
            '产品': 'product',
            '产品名称': 'product',
            '出货量': 'quantity',
            '数量': 'quantity',
            '吨': 'quantity',
            '出货量(吨)': 'quantity',
            '金额': 'amount'
        }

        # 重命名列
        for old_name, new_name in column_mapping.items():
            if old_name in df.columns:
                df.rename(columns={old_name: new_name}, inplace=True)

        # 确保必要的列存在
        required_cols = ['date', 'region', 'office', 'product', 'quantity']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            logger.warning(f"销售数据缺少必要列: {missing_cols}")

        # 转换日期格式
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')

        # 确保数量为数值类型
        if 'quantity' in df.columns:
            df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(0)

        # 标识核心餐饮产品
        if 'product' in df.columns:
            df['is_catering'] = df['product'].astype(str).str.contains('餐饮', na=False)

        logger.info(f"销售数据清洗完成: {len(df)} 行")
        return df

    def clean_delivery_data(self, df):
        """清洗提货数据"""
        if df is None:
            return None

        # 复制数据避免修改原数据
        df = df.copy()

        # 标准化列名
        column_mapping = {
            '日期': 'date',
            '日期时间': 'date',
            '大区': 'region',
            '区域': 'region',
            '办事处': 'office',
            '客户': 'customer',
            '产品': 'product',
            '产品名称': 'product',
            '提货量': 'quantity',
            '数量': 'quantity',
            '吨': 'quantity',
            '提货量(吨)': 'quantity',
            '金额': 'amount'
        }

        # 重命名列
        for old_name, new_name in column_mapping.items():
            if old_name in df.columns:
                df.rename(columns={old_name: new_name}, inplace=True)

        # 确保必要的列存在
        required_cols = ['date', 'region', 'office', 'product', 'quantity']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            logger.warning(f"提货数据缺少必要列: {missing_cols}")

        # 转换日期格式
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'], errors='coerce')

        # 确保数量为数值类型
        if 'quantity' in df.columns:
            df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(0)

        logger.info(f"提货数据清洗完成: {len(df)} 行")
        return df

    def clean_target_data(self, df):
        """清洗目标数据"""
        if df is None:
            return None

        # 复制数据避免修改原数据
        df = df.copy()

        # 标准化列名
        column_mapping = {
            '大区': 'region',
            '区域': 'region',
            '办事处': 'office',
            '目标出货量': 'target_quantity',
            '目标提货量': 'target_delivery_quantity',
            '目标(吨)': 'target_quantity',
            '月度目标': 'target_quantity'
        }

        # 重命名列
        for old_name, new_name in column_mapping.items():
            if old_name in df.columns:
                df.rename(columns={old_name: new_name}, inplace=True)

        # 确保目标数量为数值类型
        if 'target_quantity' in df.columns:
            df['target_quantity'] = pd.to_numeric(df['target_quantity'], errors='coerce').fillna(0)

        logger.info(f"目标数据清洗完成: {len(df)} 行")
        return df

    def process(self, sales_data, delivery_data, target_data):
        """处理所有数据"""
        logger.info("开始处理数据...")

        # 清洗数据
        sales_clean = self.clean_sales_data(sales_data)
        delivery_clean = self.clean_delivery_data(delivery_data)
        target_clean = self.clean_target_data(target_data)

        # 按日期汇总数据
        result = {
            'sales': sales_clean,
            'delivery': delivery_clean,
            'target': target_clean,
            'processed_at': datetime.now()
        }

        logger.info("数据处理完成")
        return result


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)

    # 模拟数据
    sales_df = pd.DataFrame({
        '日期': ['2024-01-01', '2024-01-02'],
        '大区': ['佛山大区一', '佛山大区二'],
        '办事处': ['办事处1', '办事处2'],
        '产品': ['产品A', '产品B'],
        '出货量(吨)': [10.5, 20.3]
    })

    delivery_df = pd.DataFrame({
        '日期': ['2024-01-01', '2024-01-02'],
        '大区': ['佛山大区一', '佛山大区二'],
        '办事处': ['办事处1', '办事处2'],
        '产品': ['产品A', '产品B'],
        '提货量(吨)': [8.5, 15.2]
    })

    processor = DataProcessor()
    result = processor.process(sales_df, delivery_df, None)

    print("处理完成")
