import pymysql
import os
#封装获取MySQL连接对象
def get_mysql_conn():
    return pymysql.connect(
        host="localhost",
        port=3306,
        user="root",
        password=os.getenv("DB_PASSWORD"),
        database="suse_agent",
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )

#封装关闭MySQL连接
def close_mysql_conn(cursor,conn):
    cursor.close() # 关闭游标对象
    conn.close() # 关闭数据库连接对象