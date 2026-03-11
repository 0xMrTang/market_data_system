import os
import logging
from data_manager import DatabaseManager, DataDownloader

# 配置简单的日志输出，方便在执行时看到是否有成功获取和保存
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    # 使用当前目录的 market_data.db
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "market_data.db")
    db_url = f"sqlite:///{db_path}"
    
    logging.info(f"Connecting to database at {db_url}")
    db_manager = DatabaseManager(db_url)
    downloader = DataDownloader(db_manager)
    
    # 你指定的需要更新和补全的标的，^GSPC(标准普尔500指数)，^VIX(恐慌指数)
    symbols_to_update = ["^GSPC", "^VIX"]
    
    logging.info(f"Starting fetch and update for {symbols_to_update} ...")
    try:
        downloader.fetch_and_update(symbols_to_update)
        logging.info("Data fetch and update successfully completed!")
    except Exception as e:
        logging.error(f"Error occurred during data update: {e}")

if __name__ == "__main__":
    main()
