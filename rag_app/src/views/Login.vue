<template>
  <div class="login-page">
    <!-- 明亮背景装饰 -->
    <div class="bg-shape bg-shape-1"></div>
    <div class="bg-shape bg-shape-2"></div>

    <div class="login-container">
      <div class="login-header">
        <h2 class="login-title">欢迎登录</h2>
        <p class="login-subtitle">请输入您的账号信息以继续</p>
      </div>

      <form class="login-form" @submit.prevent>
        <div class="form-group">
          <label class="form-label">用户名</label>
          <input
            type="text"
            placeholder="请输入用户名"
            v-model="username"
            :disabled="isSend"
            class="form-input"
          />
        </div>

        <!-- 验证码区域：增加平滑的展开动画 -->
        <div class="form-group code-group" v-show="isSend">
          <label class="form-label">验证码</label>
          <input
            type="text"
            placeholder="请输入邮箱验证码"
            v-model="code"
            class="form-input"
          />
        </div>

        <div class="form-actions">
          <!-- 发送验证码按钮 -->
          <button
            type="button"
            v-show="!isSend"
            @click="sendEmail"
            class="btn btn-primary"
          >
            发送验证码
          </button>

          <!-- 倒计时禁用状态按钮 -->
          <button
            type="button"
            v-show="isSend && countdown > 0"
            disabled
            class="btn btn-disabled"
          >
            {{ countdown }}秒后重新发送
          </button>

          <!-- 验证并登录按钮 -->
          <button
            type="button"
            v-show="isSend"
            @click="verifyCode"
            class="btn btn-success"
          >
            验证并登录
          </button>
        </div>
        <!-- 注册入口 -->
        <div class="form-footer">
          还没有账号？<router-link to="/register" class="register-link">立即注册</router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
/* eslint-disable vue/multi-word-component-names */
export default {
  name: "Login",
  data() {
    return {
      username: '',   // 用户名
      receiver: '',   // 收件方邮箱
      code: '',       // 验证码
      isSend: false,  // 是否发送验证码 --- 用于控制是否显示验证码框，是否禁用发送按钮、禁用用户名输入
      // 倒计时相关数据
      countdown: 60,
      timer: null,
    }
  },
  methods: {
    // 倒计时逻辑
    startCountdown() {
      this.countdown = 60;
      this.timer = setInterval(() => {
        this.countdown--;
        if (this.countdown <= 0) {
          clearInterval(this.timer);
          this.timer = null;
        }
      }, 1000);
    },

    sendEmail(){
      // 检查用户名是否为空
      if (!this.username || !this.username.trim()) {
        this.$message.warning('请输入用户名');
        return;
      }

      this.isSend=true; //显示验证码的框、禁用发送按钮、禁用用户名输入、显示验证码按钮
      this.startCountdown(); // 【新增】触发倒计时

      // 使用axios库发送HTTP请求，访问服务器中邮件发送接口
      this.$axios({
        url:'users/sendEmail', //请求地址---fastapi的接口
        method:'post', //请求方式
        data:{ // 请求参数，key必须和fastapi就扣函数的参数一致
          username:this.username.trim(),
        }
      }).then(res =>{// 接收服务器返回的数据、res是形参、res.data是返回的数据
        // 提取服务器返回数据中的data内容---接收方的邮箱号信息
        let code = res.data.code;
        let data = res.data.data;
        if (code === 200) {
          this.$message.success('发送成功！');
          this.receiver = data;
        } else {
          this.$message.error(res.data.msg || '发送失败！');
          // 发送失败时重置状态
          this.isSend = false;
          this.countdown = 0;
          if (this.timer) {
            clearInterval(this.timer);
            this.timer = null;
          }
        }
      }).catch(err => {
        console.error('发送验证码失败:', err);
        this.$message.error('发送验证码失败，请重试');
        // 请求异常时重置状态
        this.isSend = false;
        this.countdown = 0;
        if (this.timer) {
          clearInterval(this.timer);
          this.timer = null;
        }
      });
    },

    verifyCode(){
      // 检查是否已获取到邮箱
      if (!this.receiver) {
        this.$message.error('请先点击"发送验证码"获取验证码');
        return;
      }

      // 检查验证码是否为空
      if (!this.code || !this.code.trim()) {
        this.$message.warning('请输入验证码');
        return;
      }

      // 验证验证码
      this.$axios({
        url: '/users/verifyCode',
        method: 'post',
        data: {
          receiver: this.receiver,//接收方邮箱号
          code: this.code.trim() //验证码
        }
      }).then(res => {
        if (res.data.code === 200) {
          this.$message.success('登录成功！');
          // 把用户名保存到sessionStorage中
          sessionStorage.setItem('username', this.username);
          sessionStorage.setItem('email', this.receiver);
          // 跳转到聊天页面
          setTimeout(() => {
            // 使用路由跳转
            this.$router.push('/chat');
          }, 1500); // 延迟1.5s后跳转到聊天页面
        } else {
          this.$message.error(res.data.msg || '登录失败！');
        }
      }).catch(err => {
        console.error('验证失败:', err);
        this.$message.error('验证失败，请重试');
      })
    },
  },
  mounted() {},
  // 【新增】组件销毁时清除定时器，防止内存泄漏
  beforeDestroy() {
    if (this.timer) {
      clearInterval(this.timer);
    }
  },
}
</script>

<style scoped>
/* 明亮清新的页面整体布局 */
.login-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f8fafc; /* 极其柔和的亮灰白底色 */
  position: relative;
  overflow: hidden;
  padding: 20px;
}

/* 明亮的背景装饰光晕 */
.bg-shape {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.4;
  z-index: 0;
}
.bg-shape-1 {
  width: 500px; height: 500px;
  background: #818cf8; /* 柔和的蓝紫色 */
  top: -150px; right: -100px;
}
.bg-shape-2 {
  width: 400px; height: 400px;
  background: #38bdf8; /* 清新的天蓝色 */
  bottom: -100px; left: -100px;
}

/* 登录卡片容器 - 纯净的白底微阴影 */
.login-container {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(16px);
  padding: 45px 40px;
  border-radius: 24px;
  border: 1px solid rgba(255, 255, 255, 0.9);
  box-shadow: 0 20px 40px -10px rgba(15, 23, 42, 0.08);
  width: 100%;
  max-width: 420px;
  position: relative;
  z-index: 1;
}

/* 头部排版 */
.login-header {
  text-align: center;
  margin-bottom: 35px;
}
.login-title {
  color: #1e293b; /* 深灰色字体，比纯黑更柔和 */
  font-size: 28px;
  font-weight: 700;
  margin: 0 0 8px 0;
  letter-spacing: 0.5px;
}
.login-subtitle {
  color: #64748b;
  font-size: 14px;
  margin: 0;
}

/* 表单输入框细节 */
.form-group {
  margin-bottom: 22px;
}
.form-label {
  display: block;
  color: #475569;
  font-size: 13px;
  margin-bottom: 8px;
  font-weight: 600;
}
.form-input {
  width: 100%;
  padding: 14px 16px;
  background: #ffffff;
  border: 1.5px solid #e2e8f0;
  border-radius: 12px;
  font-size: 15px;
  color: #334155;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-sizing: border-box;
}
.form-input::placeholder {
  color: #94a3b8;
}
/* 聚焦时的明亮发光边框效果 */
.form-input:focus {
  border-color: #6366f1;
  outline: none;
  background: #ffffff;
  box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.12);
}
/* 禁用状态的精致处理 */
.form-input:disabled {
  background: #f1f5f9;
  border-color: #e2e8f0;
  color: #94a3b8;
  cursor: not-allowed;
}

/* 验证码区域的平滑过渡 */
.code-group {
  animation: slideDown 0.3s ease-out forwards;
}
@keyframes slideDown {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 按钮区域与交互反馈 */
.form-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 30px;
}
.btn {
  padding: 14px;
  border: none;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  letter-spacing: 0.5px;
}
/* 主操作按钮 */
.btn-primary {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
}
.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(99, 102, 241, 0.45);
}
.btn-primary:active {
  transform: translateY(0);
}

/* 验证成功按钮 */
.btn-success {
  background: linear-gradient(135deg, #10b981, #059669);
  color: #fff;
  box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3);
}
.btn-success:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(16, 185, 129, 0.45);
}
.btn-success:active {
  transform: translateY(0);
}

/* 倒计时禁用按钮 */
.btn-disabled {
  background: #f1f5f9;
  color: #94a3b8;
  cursor: not-allowed;
  border: 1.5px solid #e2e8f0;
}

/* 底部注册入口 */
.form-footer {
  text-align: center;
  margin-top: 20px;
  color: #64748b;
  font-size: 14px;
}
.register-link {
  color: #6366f1;
  text-decoration: none;
  font-weight: 600;
  margin-left: 4px;
}
.register-link:hover {
  text-decoration: underline;
}

/* 响应式微调 */
@media (max-width: 480px) {
  .login-container {
    padding: 35px 25px;
  }
  .login-title {
    font-size: 24px;
  }
}
</style>