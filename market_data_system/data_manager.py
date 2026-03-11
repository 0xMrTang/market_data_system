import logging
import pandas as pd
from datetime import datetime, timezone
from typing import List, Optional, Union, Dict, Any
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, UniqueConstraint
from sqlalchemy.orm import declarative_base, sessionmaker, Session

# --- 1. Schema 定义 (SQLAlchemy Models) ---
Base = declarative_base()

class MarketData(Base):
    __tablename__ = 'market_data'
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), index=True)
    timestamp = Column(DateTime, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Integer)
    __table_args__ = (UniqueConstraint('symbol', 'timestamp', name='uix_symbol_timestamp'),)

class DailyMarketData(Base):
    __tablename__ = 'daily_market_data'
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), index=True)
    timestamp = Column(DateTime, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Integer)
    __table_args__ = (UniqueConstraint('symbol', 'timestamp', name='uix_daily_symbol_timestamp'),)

class CompanyAnnouncement(Base):
    __tablename__ = 'company_announcement'
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), index=True)
    publish_time = Column(DateTime, index=True)
    accession_number = Column(String(50), unique=True, index=True)
    form_type = Column(String(20))
    ai_analysis_notes = Column(String, nullable=True)

# --- 2. Pydantic 数据校验模型 ---

class MarketDataSchema(BaseModel):
    symbol: str
    timestamp: datetime
    open: float = Field(gt=0)
    high: float = Field(gt=0)
    low: float = Field(gt=0)
    close: float = Field(gt=0)
    volume: int = Field(ge=0)

    @field_validator('timestamp')
    @classmethod
    def ensure_naive_utc(cls, v: datetime) -> datetime:
        if v.tzinfo is not None:
            return v.astimezone(timezone.utc).replace(tzinfo=None)
        return v

class AnnouncementSchema(BaseModel):
    symbol: str
    publish_time: datetime
    accession_number: str
    form_type: str
    ai_analysis_notes: Optional[str] = ""

# --- 3. 核心存取纯函数 ---

def init_db(db_url: str) -> sessionmaker:
    """初始化数据库并返回 Session 工厂"""
    engine = create_engine(db_url)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)

def get_latest_timestamp(session: Session, symbol: str, interval: str = '1m') -> Optional[datetime]:
    """查询最新时间戳"""
    model = MarketData if interval == '1m' else DailyMarketData
    record = session.query(model)\
                    .filter_by(symbol=symbol)\
                    .order_by(model.timestamp.desc())\
                    .first()
    return record.timestamp if record else None

def save_market_data(session: Session, symbol: str, df: pd.DataFrame, interval: str = '1m') -> None:
    """将 DataFrame 保存进库，实现 Upsert 逻辑"""
    if df is None or df.empty:
        return
        
    model = MarketData if interval == '1m' else DailyMarketData
    
    # 1. 批量验证与转换数据 (Pydantic)
    valid_items: List[MarketDataSchema] = []
    for date_index, row in df.iterrows():
        item = MarketDataSchema(
            symbol=symbol,
            timestamp=date_index.to_pydatetime(),
            open=float(row['Open']),
            high=float(row['High']),
            low=float(row['Low']),
            close=float(row['Close']),
            volume=int(row['Volume'])
        )
        valid_items.append(item)
    
    if not valid_items:
        return

    # 2. 查询已存在的记录进行对比
    min_ts = min(item.timestamp for item in valid_items)
    max_ts = max(item.timestamp for item in valid_items)
    
    existing_records = session.query(model).filter(
        model.symbol == symbol,
        model.timestamp >= min_ts,
        model.timestamp <= max_ts
    ).all()
    
    # Map by timestamp for fast O(1) lookup
    existing_map = {r.timestamp: r for r in existing_records}
    
    # 3. 执行 Upsert 逻辑
    to_add = []
    for item in valid_items:
        if item.timestamp in existing_map:
            # 数据已存在，执行更新 (Upsert)
            rec = existing_map[item.timestamp]
            if rec.close != item.close or rec.volume != item.volume:
                logging.info(f"Upserting {symbol} at {item.timestamp}: Price/Vol changed.")
                rec.open, rec.high, rec.low, rec.close, rec.volume = \
                    item.open, item.high, item.low, item.close, item.volume
        else:
            # 数据不存在，准备插入
            to_add.append(model(**item.model_dump()))
    
    if to_add:
        session.bulk_save_objects(to_add)
    
    session.commit()

def save_announcements(session: Session, records_list: List[Dict[str, Any]]) -> None:
    """保存公告信息，带 Pydantic 校验和排重"""
    if not records_list:
        return
            
    # 验证数据
    valid_items = [AnnouncementSchema(**r) for r in records_list]
    acc_nums = [item.accession_number for item in valid_items]
    
    # 排重检查
    existing = session.query(CompanyAnnouncement.accession_number).filter(
        CompanyAnnouncement.accession_number.in_(acc_nums)
    ).all()
    existing_accs = {r[0] for r in existing}
    
    to_insert = []
    for item in valid_items:
        if item.accession_number in existing_accs:
            logging.warning(f"Duplicate announcement: {item.accession_number} skipped.")
            continue
        to_insert.append(CompanyAnnouncement(**item.model_dump()))
        existing_accs.add(item.accession_number)
    
    if to_insert:
        session.bulk_save_objects(to_insert)
        session.commit()
