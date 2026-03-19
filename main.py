#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据板块自动化系统 - 主程序入口

功能：
1. 自动检测 input 目录的新文件
2. 提取和处理数据
3. 生成日报表、周报表、月报表
4. 保存报表到 output 目录
"""

import os
import sys
import logging
from datetime import datetime
from pathlib import Path

# 添加 src 目录到 Python 路径
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from extract import DataExtractor
from process import DataProcessor
from report import ReportGenerator


def setup_logging():
    """配置日志"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    log_file = log_dir / f"data_automation_{datetime.now().strftime('%Y%m%d')}.log"

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)


def main():
    """主函数"""
    logger = setup_logging()
    logger.info("=" * 50)
    logger.info("数据板块自动化系统启动")
    logger.info("=" * 50)

    try:
        # 1. 数据提取
        logger.info("步骤1: 开始提取数据...")
        extractor = DataExtractor()
        sales_data, delivery_data, target_data = extractor.extract_all()

        if sales_data is None or delivery_data is None:
            logger.error("数据提取失败，请检查 input 目录中的文件")
            return

        logger.info(f"提取销售数据: {len(sales_data)} 行")
        logger.info(f"提取提货数据: {len(delivery_data)} 行")

        # 2. 数据处理
        logger.info("步骤2: 开始处理数据...")
        processor = DataProcessor()
        processed_data = processor.process(sales_data, delivery_data, target_data)

        logger.info("数据处理完成")

        # 3. 生成报表
        logger.info("步骤3: 开始生成报表...")
        reporter = ReportGenerator()

        # 生成日报表
        logger.info("生成日报表...")
        daily_report = reporter.generate_daily_report(processed_data)
        daily_file = reporter.save_report(daily_report, "daily")
        logger.info(f"日报表已保存: {daily_file}")

        # 生成周报表
        logger.info("生成周报表...")
        weekly_report = reporter.generate_weekly_report(processed_data)
        weekly_file = reporter.save_report(weekly_report, "weekly")
        logger.info(f"周报表已保存: {weekly_file}")

        # 生成月报表
        logger.info("生成月报表...")
        monthly_report = reporter.generate_monthly_report(processed_data)
        monthly_file = reporter.save_report(monthly_report, "monthly")
        logger.info(f"月报表已保存: {monthly_file}")

        logger.info("=" * 50)
        logger.info("数据处理完成！请查看 output 目录中的报表文件")
        logger.info("=" * 50)

    except Exception as e:
        logger.error(f"程序运行出错: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
