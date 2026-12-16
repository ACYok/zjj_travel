# import pymysql
# 不使用SQL原生语句写
from flask import Flask, render_template, request, Blueprint, flash, redirect, url_for
# import config
from flask_sqlalchemy import SQLAlchemy
from flask_login import login_user, login_required, current_user, logout_user
from app import db
from app.models import Attraction
from app.models import User
from app.models import Favorite

#创建蓝图
bp = Blueprint('main', __name__)

# @bp.route('/')
# def hello():
#     return 'hello world'

@bp.route('/')
def index():
    # 用 ORM 查询：查询前6条景点数据（替代原生 SQL）
    # order_by(Attraction.id) 按 ID 排序，确保结果一致
    attractions = Attraction.query.order_by(Attraction.id).limit(6).all()

    # （可选）将模型对象转为字典（若前端需要特定格式，否则可直接传模型对象给模板）
    attractionsList = []
    for attr in attractions:
        attractionsList.append({
            "id": attr.id,
            "name": attr.name,
            "address": attr.address,  # 正确映射：地址 → address
            "description": attr.description,  # 正确映射：描述 → description
            "price": float(attr.price),  # 转 float 避免 Decimal 类型前端兼容问题
            "rating": float(attr.score),  # 正确映射：评分 → rating（对应前端）
            "image_url": attr.image_url  # 正确映射：图片链接 → image_url
        })

    # print(attractionsList)  # 此时字段映射已正确
    # 传数据给模板（可直接传 attractions 模型对象，模板中用 {{ attr.name }} 访问）
    return render_template('index.html', attractions=attractionsList)

# 使用SQL原生语句写视图函数

# @bp.route('/')
# def index():
#     conn = pymysql.connect(host='127.0.0.1', port=3306, user='root',password='123456', db='zjj_travel_db')
#     cursor = conn.cursor()  # 获取游标对象
# # 这里可以添加验证用户名和密码的逻辑，例如查询数据库等操作
#     sql = 'select * from attraction limit 6 '
#     num = cursor.execute(sql)
#     res = cursor.fetchall()
#     attractionsList = []
#     for item in res:
#         attractionsList.append({"id": item[0], "name": item[1], "description": item[2], "location": item[3], "rating": item[4], "image_url": item[5]})
#     print(attractionsList)
#     cursor.close()
#     conn.close()
#     return render_template('index-1.html',attractions=attractionsList)


@bp.route('/login',methods = ['POST','GET'])
def login():
    if request.method == 'GET':
        return render_template("login.html")
    else:
        # 获取表单数据
        username = request.form.get('username')
        password = request.form.get('password')
        
        # 验证输入
        if not username or not password:
            flash('请输入用户名和密码')
            return redirect(url_for('main.login'))
        
        # 查询用户
        user = User.query.filter_by(username=username).first()
        
        # 验证用户和密码
        if not user or not user.check_password(password):
            flash('用户名或密码错误')
            return redirect(url_for('main.login'))
        
        # 登录用户
        login_user(user)
        
        # 根据用户角色重定向
        if user.is_admin():
            return redirect(url_for('main.index'))  # 管理员可以重定向到管理页面（如果有的话）
        else:
            return redirect(url_for('main.index'))  # 普通用户重定向到首页

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    else:
        # 获取表单数据
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # 验证输入
        if not username or not email or not password:
            flash('请填写所有必填字段')
            return redirect(url_for('main.register'))
        
        # 验证密码长度
        if len(password) < 6:
            flash('密码长度至少为6个字符')
            return redirect(url_for('main.register'))
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            flash('用户名已存在')
            return redirect(url_for('main.register'))
        
        # 检查邮箱是否已存在
        if User.query.filter_by(email=email).first():
            flash('邮箱已被注册')
            return redirect(url_for('main.register'))
        
        # 创建新用户
        new_user = User(username=username, email=email)
        new_user.set_password(password)  # 设置密码（会自动哈希加密）
        
        # 保存到数据库
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('注册成功，请登录')
            return redirect(url_for('main.login'))
        except Exception as e:
            db.session.rollback()
            flash('注册失败，请稍后重试')
            return redirect(url_for('main.register'))

# 个人中心页面
@bp.route('/profile')
@login_required
def profile():
    """个人中心页面，显示用户基本信息"""
    return render_template('profile.html', user=current_user)


@bp.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        old_password = request.form.get('old_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        # 验证旧密码是否正确
        if not current_user.check_password(old_password):
            flash('原密码错误', 'danger')
            return render_template('change_password.html')
        
        # 验证新密码长度
        if len(new_password) < 6:
            flash('新密码长度至少为6个字符', 'danger')
            return render_template('change_password.html')
        
        # 验证两次输入的新密码是否一致
        if new_password != confirm_password:
            flash('两次输入的新密码不一致', 'danger')
            return render_template('change_password.html')
        
        # 更新密码
        current_user.set_password(new_password)
        db.session.commit()
        flash('密码修改成功，请重新登录', 'success')
        return redirect(url_for('main.login'))
    
    return render_template('change_password.html')


@bp.route('/add_favorite/<int:attraction_id>', methods=['POST'])
@login_required
def add_favorite(attraction_id):
    # 检查景点是否存在
    attraction = Attraction.query.get_or_404(attraction_id)
    
    # 检查是否已经收藏
    existing_favorite = Favorite.query.filter_by(
        user_id=current_user.id,
        attraction_id=attraction_id
    ).first()
    
    if existing_favorite:
        flash('该景点已在收藏列表中', 'warning')
    else:
        # 添加收藏
        new_favorite = Favorite(
            user_id=current_user.id,
            attraction_id=attraction_id
        )
        db.session.add(new_favorite)
        db.session.commit()
        flash('收藏成功', 'success')
    
    # 返回来源页面或景点详情页
    return redirect(request.referrer or url_for('main.attractions'))


@bp.route('/remove_favorite/<int:attraction_id>', methods=['POST'])
@login_required
def remove_favorite(attraction_id):
    # 查找并删除收藏
    favorite = Favorite.query.filter_by(
        user_id=current_user.id,
        attraction_id=attraction_id
    ).first()
    
    if favorite:
        db.session.delete(favorite)
        db.session.commit()
        flash('已取消收藏', 'success')
    else:
        flash('未找到该收藏记录', 'danger')
    
    # 返回来源页面或收藏列表页
    return redirect(request.referrer or url_for('main.favorites'))


@bp.route('/favorites')
@login_required
def favorites():
    # 查询用户的收藏列表
    favorites = Favorite.query.filter_by(user_id=current_user.id).all()
    
    # 获取收藏的景点信息
    favorite_attractions = []
    for fav in favorites:
        attraction = Attraction.query.get(fav.attraction_id)
        if attraction:
            favorite_attractions.append({
                'id': attraction.id,
                'name': attraction.name,
                'address': attraction.address,
                'price': attraction.price,
                'score': attraction.score,
                'image_url': attraction.image_url,
                'created_at': fav.created_at
            })
    
    return render_template('favorites.html', favorite_attractions=favorite_attractions)

@bp.route('/about')
def about():
    return render_template('about.html')

@bp.route('/weather')
def weather():
    return render_template('weather.html')

@bp.route('/attractions')
def attractions():
    # 获取查询参数
    search_query = request.args.get('search', '').strip()
    category = request.args.get('category', 'all')
    min_score = request.args.get('min_score', type=float)
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    page = request.args.get('page', 1, type=int)
    
    # 构建查询
    query = Attraction.query
    
    # 搜索功能
    if search_query:
        query = query.filter(
            (Attraction.name.contains(search_query)) | 
            (Attraction.description.contains(search_query)) |
            (Attraction.address.contains(search_query))
        )
    
    # 评分筛选
    if min_score is not None:
        query = query.filter(Attraction.score >= min_score)
    
    # 价格筛选
    if min_price is not None:
        query = query.filter(Attraction.price >= min_price)
    if max_price is not None:
        query = query.filter(Attraction.price <= max_price)
    
    # 分页
    per_page = 9
    attractions = query.paginate(page=page, per_page=per_page, error_out=False)
    
    # 获取价格范围
    min_price_all = db.session.query(db.func.min(Attraction.price)).scalar() or 0
    max_price_all = db.session.query(db.func.max(Attraction.price)).scalar() or 1000
    
    return render_template(
        'attractions.html',
        attractions=attractions,
        search_query=search_query,
        min_score=min_score,
        min_price=min_price,
        max_price=max_price,
        min_price_all=min_price_all,
        max_price_all=max_price_all
    )

@bp.route('/attraction/<int:id>')
def attraction_detail(id):
    # 查询指定ID的景点
    attraction = Attraction.query.get_or_404(id)
    
    # 检查当前用户是否已收藏此景点
    is_favorited = False
    if current_user.is_authenticated:
        favorite = Favorite.query.filter_by(
            user_id=current_user.id,
            attraction_id=id
        ).first()
        is_favorited = favorite is not None
    
    # 获取相关推荐（简单实现：排除当前景点，获取评分最高的4个景点）
    related_attractions = Attraction.query.filter(
        Attraction.id != id
    ).order_by(Attraction.score.desc()).limit(4).all()
    
    return render_template(
        'attraction_detail.html',
        attraction=attraction,
        is_favorited=is_favorited,
        related_attractions=related_attractions
    )

@bp.route('/logout')
def logout():
    return redirect(url_for('main.login'))