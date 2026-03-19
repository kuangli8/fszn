#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据提取模块

功能：从 ERP 导出的 Excel 文件中提取销售明细、提货明细和目标数据
"""

import os
import logging
from pathlib import Path
import pandas as pd
from datetime import datetime

logger = logging.getLogger(__name__)


class DataExtractor:
    """数据提取器"""

    def __init__(self, input_dir="data/input"):
        self.input_dir = Path(input_dir)
        self.input_dir.mkdir(parents=True, exist_ok=True)

    def find_latest_file(self, pattern):
        """查找最新的匹配文件"""
        files = list(self.input_dir.glob(pattern))
        if not files:
            return None
        # 按修改时间排序，返回最新的文件
        files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        return files[0]

    def extract_sales_data(self):
        """提取销售明细数据"""
        logger.info("开始提取销售明细数据...")

        # 尝试多种可能的文件名模式
        patterns = [
            "销售明细*.xlsx",
            "销售*.xlsx",
            "*销售*.xlsx",
            "出货明细*.xlsx",
            "出货*.xlsx",
            "*出货*.xlsx"
        ]

        file_path = None
        for pattern in patterns:
            file_path = self.find_latest_file(pattern)
            if file_path:
                logger.info(f"找到销售数据文件: {file_path.name}")
                break

        if not file_path:
            logger.warning("未找到销售明细文件")
            return None

        try:
            # 读取 Excel 文件
            df = pd.read_excel(file_path)

            # 标准化列名
            df.columns = [str(col).strip() for col in df.columns]

            logger.info(f"成功提取销售数据: {len(df)} 行, {len(df.columns)} 列")
            logger.info(f"列名: {list(df.columns)}")

            return df

        except Exception as e:
            logger.error(f"读取销售数据文件失败: {str(e)}")
            return None

    def extract_delivery_data(self):
        """提取提货明细数据"""
        logger.info("开始提取提货明细数据...")

        # 尝试多种可能的文件名模式
        patterns = [
            "提货明细*.xlsx",
            "提货*.xlsx",
            "*提货*.xlsx"
        ]

        file_path = None
        for pattern in patterns:
            file_path = self.find_latest_file(pattern)
            if file_path:
                logger.info(f"找到提货数据文件: {file_path.name}")
                break

        if not file_path:
            logger.warning("未找到提货明细文件")
            return None

        try:
            # 读取 Excel 文件
            df = pd.read_excel(file_path)

            # 标准化列名
            df.columns = [str(col).strip() for col in df.columns]

            logger.info(f"成功提取提货数据: {len(df)} 行, {len(df.columns)} 列")
            logger.info(f"列名: {list(df.columns)}")

            return df

        except Exception as e:
            logger.error(f"读取提货数据文件失败: {str(e)}")
            return None

    def extract_target_data(self):
        """提取目标数据"""
        logger.info("开始提取目标数据...")

        # 尝试多种可能的文件名模式
        patterns = [
            "目标*.xlsx",
            "*目标*.xlsx",
            "计划*.xlsx",
            "*计划*.xlsx"
        ]

        file_path = None
        for pattern in patterns:
            file_path = self.find_latest_file(pattern)
            if file_path:
                logger.info(f"找到目标数据文件: {file_path.name}")
                break

        if not file_path:
            logger.warning("未找到目标数据文件，将使用默认目标值")
            return None

        try:
            # 读取 Excel 文件
            df = pd.read_excel(file_path)

            # 标准化列名
            df.columns = [str(col).strip() for col in df.columns]

            logger.info(f"成功提取目标数据: {len(df)} 行, {len(df.columns)} 列")

            return df

        except Exception as e:
            logger.error(f"读取目标数据文件失败: {str(e)}")
            return None

    def extract_all(self):
        """提取所有数据"""
        sales_data = self.extract_sales_data()
        delivery_data = self.extract_delivery_data()
        target_data = self.extract_target_data()

        return sales_data, delivery_data, target_data


if __name__ == "__main__":
    # 测试代码
    logging.basicConfig(level=logging.INFO)
    extractor = DataExtractor()
    sales, delivery, target = extractor.extract_all()

    if sales is not None:
        print(f"销售数据: {len(sales)} 行")
    if delivery is not None:
        print(f"提货数据: {len(delivery)} 行")
    if target is not None:
        print(f"目标数据: {len(target)} 行")
