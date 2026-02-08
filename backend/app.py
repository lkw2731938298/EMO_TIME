# 导入Flask核心模块
from flask import Flask, request, jsonify
# 解决前后端跨域
from flask_cors import CORS
# 操作MySQL
import pymysql
# 处理MySQL连接异常
from pymysql import OperationalError, IntegrityError

# 初始化Flask应用
app = Flask(__name__)
# 允许跨域（允许前端5173端口访问，*表示允许所有端口，开发环境可用）
CORS(app, resources=r'/*')

# -------------------------- 配置MySQL连接（修改为你自己的！） --------------------------
MYSQL_CONFIG = {
    'host': '127.0.0.1',    # MySQL主机地址（本地默认127.0.0.1）
    'port': 3306,           # MySQL端口（默认3306）
    'user': 'root',         # MySQL用户名（自己的，比如root）
    'password': '123456',  # 重点：替换成你自己的MySQL密码
    'database': 'emo_login_db', # 之前创建的数据库名
    'charset': 'utf8mb4'    # 字符集
}

# -------------------------- 封装MySQL连接方法（复用） --------------------------
def get_mysql_conn():
    """获取MySQL连接对象和游标"""
    try:
        # 建立连接
        conn = pymysql.connect(**MYSQL_CONFIG)
        # 游标：返回字典格式的结果（方便后续取值）
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        return conn, cursor
    except OperationalError as e:
        # 连接失败（比如密码错误、MySQL未启动）
        return None, f"MySQL连接失败：{str(e)}"

# -------------------------- 编写接口：用户登录 --------------------------
# -------------------------- 编写接口：用户登录 --------------------------
@app.route('/api/login', methods=['POST'])
def user_login():
    # 获取前端传递的JSON数据
    req_data = request.get_json()
    username = req_data.get('username')
    password = req_data.get('password')

    # 基础校验：参数是否为空
    if not all([username, password]):
        return jsonify({'code': 400, 'msg': '用户名和密码不能为空'})

    # 连接MySQL并验证
    conn, cursor = get_mysql_conn()
    if not conn:  # 连接失败
        return jsonify({'code': 500, 'msg': cursor})

    try:
        # 核心修改：SQL查询增加is_admin字段
        sql = "SELECT username, password, is_admin FROM user_info WHERE username = %s"
        cursor.execute(sql, (username,))
        user = cursor.fetchone()

        if not user:  # 用户名不存在
            return jsonify({'code': 401, 'msg': '用户名不存在'})
        if user['password'] != password:  # 密码错误
            return jsonify({'code': 401, 'msg': '密码错误'})

        # 登录成功：核心修改：返回username + is_admin（密码不返回，安全）
        return jsonify({
            'code': 200,
            'msg': '登录成功！',
            'data': {
                'username': user['username'],
                'is_admin': user['is_admin']  # 返沪身份标识
            }
        })
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'服务器异常：{str(e)}'})
    finally:
        cursor.close()
        conn.close()
# -------------------------- 编写接口：用户注册 --------------------------
@app.route('/api/register', methods=['POST'])  # 接口地址：/api/register，POST请求
def user_register():
    # 获取前端参数
    req_data = request.get_json()
    username = req_data.get('username')
    password = req_data.get('password')

    # 基础校验
    if not all([username, password]):
        return jsonify({'code': 400, 'msg': '用户名和密码不能为空'})
    if len(username) < 3 or len(username) > 10:
        return jsonify({'code': 400, 'msg': '用户名长度需3-10位'})
    if len(password) < 6 or len(password) > 16:
        return jsonify({'code': 400, 'msg': '密码长度需6-16位'})

    # 连接MySQL
    conn, cursor = get_mysql_conn()
    if not conn:
        return jsonify({'code': 500, 'msg': cursor})

    try:
        # 执行SQL：插入新用户
        sql = "INSERT INTO user_info (username, password) VALUES (%s, %s)"
        cursor.execute(sql, (username, password))
        conn.commit()  # 提交事务（插入/修改/删除必须提交）
        return jsonify({'code': 200, 'msg': '注册成功！请登录'})
    except IntegrityError:
        # 唯一键冲突：用户名已存在
        return jsonify({'code': 400, 'msg': '用户名已存在，请更换'})
    except Exception as e:
        conn.rollback()  # 异常回滚事务
        return jsonify({'code': 500, 'msg': f'服务器异常：{str(e)}'})
    finally:
        cursor.close()
        conn.close()


# -------------------------- 用户管理接口：查询所有用户 --------------------------
@app.route('/api/user/list', methods=['GET'])
def get_user_list():
    conn, cursor = get_mysql_conn()
    if not conn:
        return jsonify({'code': 500, 'msg': cursor})
    try:
        sql = "SELECT id, username, is_admin FROM user_info ORDER BY id DESC"
        cursor.execute(sql)
        user_list = cursor.fetchall()
        return jsonify({
            'code': 200,
            'msg': '获取用户列表成功',
            'data': user_list
        })
    except Exception as e:
        return jsonify({'code': 500, 'msg': f'服务器异常：{str(e)}'})
    finally:
        cursor.close()
        conn.close()


# -------------------------- 用户管理接口：新增用户 --------------------------
@app.route('/api/user/add', methods=['POST'])
def add_user():
    req_data = request.get_json()
    username = req_data.get('username')
    password = req_data.get('password')
    is_admin = int(req_data.get('is_admin', 0))

    # 基础校验
    if not all([username, password]):
        return jsonify({'code': 400, 'msg': '用户名和密码不能为空'})
    if len(username) < 3 or len(username) > 10:
        return jsonify({'code': 400, 'msg': '用户名长度需3-10位'})
    if len(password) < 6 or len(password) > 16:
        return jsonify({'code': 400, 'msg': '密码长度需6-16位'})

    conn, cursor = get_mysql_conn()
    if not conn:
        return jsonify({'code': 500, 'msg': cursor})
    try:
        # 检查用户名是否已存在
        cursor.execute("SELECT * FROM user_info WHERE username = %s", (username,))
        if cursor.fetchone():
            return jsonify({'code': 400, 'msg': '用户名已存在'})
        # 插入新用户
        sql = "INSERT INTO user_info (username, password, is_admin) VALUES (%s, %s, %s)"
        cursor.execute(sql, (username, password, is_admin))
        conn.commit()
        return jsonify({'code': 200, 'msg': '新增用户成功'})
    except IntegrityError:
        return jsonify({'code': 400, 'msg': '用户名已存在'})
    except Exception as e:
        conn.rollback()
        return jsonify({'code': 500, 'msg': f'服务器异常：{str(e)}'})
    finally:
        cursor.close()
        conn.close()


# -------------------------- 用户管理接口：编辑用户 --------------------------
@app.route('/api/user/edit', methods=['PUT'])
def edit_user():
    req_data = request.get_json()
    user_id = req_data.get('id')
    password = req_data.get('password')
    is_admin = int(req_data.get('is_admin', 0))

    if not user_id:
        return jsonify({'code': 400, 'msg': '用户ID不能为空'})

    conn, cursor = get_mysql_conn()
    if not conn:
        return jsonify({'code': 500, 'msg': cursor})
    try:
        # 构建更新SQL（密码为空则不更新密码）
        if password:
            sql = "UPDATE user_info SET password = %s, is_admin = %s WHERE id = %s"
            cursor.execute(sql, (password, is_admin, user_id))
        else:
            sql = "UPDATE user_info SET is_admin = %s WHERE id = %s"
            cursor.execute(sql, (is_admin, user_id))
        conn.commit()
        return jsonify({'code': 200, 'msg': '编辑用户成功'})
    except Exception as e:
        conn.rollback()
        return jsonify({'code': 500, 'msg': f'服务器异常：{str(e)}'})
    finally:
        cursor.close()
        conn.close()


# -------------------------- 用户管理接口：删除用户 --------------------------
@app.route('/api/user/delete/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    if user_id == 1:  # 保护默认管理员账号
        return jsonify({'code': 400, 'msg': '禁止删除默认管理员'})

    conn, cursor = get_mysql_conn()
    if not conn:
        return jsonify({'code': 500, 'msg': cursor})
    try:
        sql = "DELETE FROM user_info WHERE id = %s"
        cursor.execute(sql, (user_id,))
        conn.commit()
        return jsonify({'code': 200, 'msg': '删除用户成功'})
    except Exception as e:
        conn.rollback()
        return jsonify({'code': 500, 'msg': f'服务器异常：{str(e)}'})
    finally:
        cursor.close()
        conn.close()

# -------------------------- 启动后端服务 --------------------------
if __name__ == '__main__':
    # 运行Flask：主机0.0.0.0（外部可访问），端口5000（前端后续请求该端口），调试模式True（开发环境）
    app.run(host='0.0.0.0', port=5000, debug=True)