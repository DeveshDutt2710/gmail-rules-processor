from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text
from datetime import datetime
from database import Base

class Email(Base):
    __tablename__ = 'emails'
    
    id = Column(Integer, primary_key=True, index=True)
    gmail_id = Column(String, unique=True, index=True)
    thread_id = Column(String, index=True)
    from_address = Column(String, index=True)
    to_address = Column(String)
    subject = Column(String, index=True)
    message_body = Column(Text)
    received_date = Column(DateTime, index=True)
    is_read = Column(Boolean, default=False)
    mailbox = Column(String, default='INBOX')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)



