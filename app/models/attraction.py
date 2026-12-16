from app import db  # 导入已初始化的 db 实例
from datetime import datetime


class Attraction(db.Model):
    # 定义表名（必须和数据库中已创建的表名一致）
    __tablename__ = 'attraction'

    # 定义字段（与数据库表字段一一对应）
    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='景点ID')
    name = db.Column(db.String(100), nullable=False, comment='景点名称')
    address = db.Column(db.String(200), nullable=False, comment='景点地址')
    description = db.Column(db.Text, comment='景点描述')
    price = db.Column(db.Numeric(10, 2), default=0.00, comment='门票价格')
    # 添加score字段，从代码中看出数据库中应该存在这个字段
    score = db.Column(db.Numeric(3, 1), default=0.0, comment='景点评分')
    image_url = db.Column(db.String(300), comment='景点图片链接')
    # 移除category字段，因为数据库中不存在这个字段
    create_time = db.Column(db.DateTime, default=datetime.utcnow, comment='创建时间')
    
    # 添加与收藏的关系
    favorited_by = db.relationship('Favorite', backref='attraction', lazy=True, cascade='all, delete-orphan')

    # 可选：定义 __repr__ 方法，方便打印模型实例
    def __repr__(self):
        return f'<Attraction {self.name}>'