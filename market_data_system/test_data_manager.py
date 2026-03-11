import pytest
import pandas as pd
from datetime import datetime, timezone
from data_manager import init_db, save_market_data, get_latest_timestamp, MarketDataSchema, DailyMarketData

@pytest.fixture
def test_db_session(tmp_path):
    # 为每个测试函数提供一个独立的内存或临时文件数据库
    db_path = tmp_path / "test.db"
    session_factory = init_db(f"sqlite:///{db_path}")
    return session_factory

def test_save_and_retrieve_latest(test_db_session):
    symbol = "AAPL"
    # 模拟数据
    df = pd.DataFrame({
        'Open': [100.0], 'High': [105.0], 'Low': [95.0], 'Close': [102.0], 'Volume': [1000]
    }, index=[pd.Timestamp("2026-03-10 10:00:00", tz="UTC")])
    
    # 执行保存函数 (纯函数，传入 session)
    session = test_db_session()
    save_market_data(session, symbol, df, interval='1m')
    session.close()
    
    # 验证最新时间 (纯函数)
    session = test_db_session()
    latest = get_latest_timestamp(session, symbol, interval='1m')
    session.close()
    
    # 断言结果 (去时区)
    assert latest == datetime(2026, 3, 10, 10, 0, 0)

def test_upsert_logic(test_db_session):
    symbol = "AAPL"
    ts = pd.Timestamp("2026-03-10 10:00:00", tz="UTC")
    
    # 第一次插入：价格 100
    df1 = pd.DataFrame({'Open': [100.0], 'High': [100.0], 'Low': [100.0], 'Close': [100.0], 'Volume': [100]}, index=[ts])
    session = test_db_session()
    save_market_data(session, symbol, df1)
    
    # 第二次插入：相同时间，价格更新为 110
    df2 = pd.DataFrame({'Open': [110.0], 'High': [110.0], 'Low': [110.0], 'Close': [110.0], 'Volume': [200]}, index=[ts])
    save_market_data(session, symbol, df2)
    session.close()
    
    # 验证数据库中的值是否已被更新 (Upsert)
    from data_manager import MarketData
    session = test_db_session()
    record = session.query(MarketData).filter_by(symbol=symbol, timestamp=ts.to_pydatetime().replace(tzinfo=None)).first()
    assert record.close == 110.0
    assert record.volume == 200
    session.close()

def test_pydantic_validation():
    # 验证非法数据是否会被 Pydantic 截获 (例如价格为负数)
    with pytest.raises(Exception):
        MarketDataSchema(symbol="AAPL", timestamp=datetime.now(), open=-5.0, high=100.0, low=100.0, close=100.0, volume=10)

