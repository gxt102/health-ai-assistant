from chat.utils import MySQLUtil


class UsersDao:
    """用户数据访问层"""

    @staticmethod
    def find_by_username(username: str):
        """
        根据用户名查询用户
        """
        conn = MySQLUtil.get_mysql_conn()
        cur = conn.cursor()
        try:
            sql = "SELECT * FROM `users` WHERE `username` = %s"
            cur.execute(sql, (username,))
            result = cur.fetchone()
            return result
        except Exception as e:
            print(f"查询用户失败: {e}")
            return None
        finally:
            MySQLUtil.close_mysql_conn(cur, conn)

    @staticmethod
    def find_by_email(email: str):
        """
        根据邮箱查询用户
        """
        conn = MySQLUtil.get_mysql_conn()
        cur = conn.cursor()
        try:
            sql = "SELECT * FROM `users` WHERE `email` = %s"
            cur.execute(sql, (email,))
            result = cur.fetchone()
            return result
        except Exception as e:
            print(f"查询用户失败: {e}")
            return None
        finally:
            MySQLUtil.close_mysql_conn(cur, conn)

    @staticmethod
    def insert_user(username: str, email: str):
        """
        插入新用户
        """
        conn = MySQLUtil.get_mysql_conn()
        cur = conn.cursor()
        try:
            sql = "INSERT INTO `users` (`username`, `email`) VALUES (%s, %s)"
            cur.execute(sql, (username, email))
            conn.commit()
            return cur.lastrowid
        except Exception as e:
            print(f"插入用户失败: {e}")
            conn.rollback()
            return None
        finally:
            MySQLUtil.close_mysql_conn(cur, conn)