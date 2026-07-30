from chat.utils import MySQLUtil

# 查询对话的历史记录---只查询当前登录用户和父节点（parent_id=0）
def query_history_by_email(email):
    conn = MySQLUtil.get_mysql_conn()
    cur = conn.cursor()
    sql = "SELECT * FROM `history` WHERE `parent_id`=0 AND `email`=%s ORDER BY `create_time` DESC;"
    cur.execute(sql, (email,))
    result = cur.fetchall()
    MySQLUtil.close_mysql_conn(cur, conn)
    return result

def query_history_all_by_id(history_id):
    conn = MySQLUtil.get_mysql_conn()
    cur = conn.cursor()
    # 查询所有相关记录，包括根消息和所有子消息，按时间升序排列
    sql = """
        SELECT `history_id`, `question`, `answer`, `parent_id`, `create_time` 
        FROM `history` 
        WHERE history_id = %s OR parent_id = %s 
        ORDER BY create_time ASC;
    """
    cur.execute(sql, [history_id, history_id])
    result = cur.fetchall()
    MySQLUtil.close_mysql_conn(cur, conn)
    return result

# 保存对话结果，返回新增的ID
def save_chat_result(question, answer, parent_id, email):
    conn = MySQLUtil.get_mysql_conn()
    cur = conn.cursor()
    try:
        sql = "INSERT INTO `history` VALUES (null, %s, %s, %s, %s, now());"
        cur.execute(sql, [question, answer, parent_id, email])
        conn.commit()
        # 获取新增的ID
        new_id = cur.lastrowid
        return new_id
    except Exception as e:
        print(e)
        conn.rollback()
        return None
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)

# 删除历史记录（同时删除所有子记录）
def delete_history(history_id, email):
    conn = MySQLUtil.get_mysql_conn()
    cur = conn.cursor()
    try:
        # 删除当前记录及其所有子记录
        sql = "DELETE FROM `history` WHERE (history_id = %s OR parent_id = %s) AND email = %s;"
        cur.execute(sql, [history_id, history_id, email])
        conn.commit()
        return True
    except Exception as e:
        print(e)
        conn.rollback()
        return False
    finally:
        MySQLUtil.close_mysql_conn(cur, conn)

if __name__ == '__main__':
    print(query_history_all_by_id(1))