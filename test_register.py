from app import create_app, db
from app.models.user import User
import sys

# 创建应用实例
app = create_app()

with app.app_context():
    try:
        # 打印数据库配置信息
        print(f"数据库URL: {app.config['SQLALCHEMY_DATABASE_URI']}")
        
        # 尝试创建所有表（如果不存在）
        print("创建数据库表...")
        db.create_all()
        print("数据库表创建完成")
        
        # 测试数据库连接
        print("测试数据库连接...")
        # 执行一个简单的查询以验证连接
        users_count = db.session.query(User).count()
        print(f"当前用户数量: {users_count}")
        
        # 如果提供了测试参数，则尝试创建测试用户
        if len(sys.argv) > 3:
            username = sys.argv[1]
            email = sys.argv[2]
            password = sys.argv[3]
            
            print(f"尝试创建测试用户: {username}")
            # 检查用户是否已存在
            existing_user = User.query.filter_by(username=username).first()
            if existing_user:
                print(f"用户 {username} 已存在")
            else:
                # 创建新用户
                new_user = User(username=username, email=email)
                new_user.set_password(password)
                db.session.add(new_user)
                db.session.commit()
                print(f"用户 {username} 创建成功！")
        
    except Exception as e:
        db.session.rollback()
        print(f"测试过程中出错: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.session.close()