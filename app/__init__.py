from flask import Flask
from flask_login import LoginManager
from config import Config
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
login_manager = LoginManager()

# 配置登录页面的端点
login_manager.login_view = 'main.login'  # 登录路由在 main 蓝图的 login 函数
login_manager.login_message = '请先登录后再访问该页面'

@login_manager.user_loader#添加 user_loader 回调
def load_user(user_id):
    # 从数据库中根据 user_id 查询用户，并返回用户对象
    # 注意：需要先导入 User 模型（避免循环导入，放在函数内导入）
    from app.models.user import User
    return User.query.get(int(user_id))  # get() 按主键查询，返回单个对象

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # 关键步骤：绑定扩展与app（必须在加载配置后执行）
    db.init_app(app)
    login_manager.init_app(app)

    #注册蓝图
    from app.routes.main import bp as main_bp
    app.register_blueprint(main_bp)

    # 导入模型并创建数据库表（确保 User 模型已定义）
    with app.app_context():
        from app.models.user import User  # 导入 User 模型
        from app.models.attraction import Attraction  # 导入 Attraction 模型
        from app.models.favorite import Favorite  # 导入 Favorite 模型
        # 创建数据库表（如果不存在）
        db.create_all()

    return app