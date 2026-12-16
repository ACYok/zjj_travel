import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'zhangjiajie-travel-secret-key'
    
    # MySQL数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://root:123456@localhost:3306/zjj_travel_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 应用配置
    DEBUG = True
    
class ProductionConfig(Config):
    DEBUG = False
    
class DevelopmentConfig(Config):
    DEBUG = True