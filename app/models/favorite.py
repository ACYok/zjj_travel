from app import db

class Favorite(db.Model):
    __tablename__ = 'favorites'
    
    # 定义复合主键，确保一个用户只能收藏一个景点一次
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    attraction_id = db.Column(db.Integer, db.ForeignKey('attraction.id'), primary_key=True)
    
    # 添加收藏时间
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # 添加唯一约束，确保用户不会重复收藏同一个景点
    __table_args__ = (db.UniqueConstraint('user_id', 'attraction_id', name='_user_attraction_uc'),)
    
    # 可选：定义 __repr__ 方法，方便打印模型实例
    def __repr__(self):
        return f'<Favorite user_id={self.user_id} attraction_id={self.attraction_id}>'