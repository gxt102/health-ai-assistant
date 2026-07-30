<template>
  <div class="register-page">
    <!-- 明亮背景装饰 -->
    <div class="bg-shape bg-shape-1"></div>
    <div class="bg-shape bg-shape-2"></div>

    <div class="register-container">
      <!-- 返回登录链接 -->
      <div class="back-link">
        <router-link to="/">← 返回登录</router-link>
      </div>

      <div class="register-header">
        <h2 class="register-title">创建账号</h2>
        <p class="register-subtitle">注册成为新用户，享受AI医疗服务</p>
      </div>

      <form class="register-form" @submit.prevent="handleRegister">
        <div class="form-group">
          <label class="form-label">用户名</label>
          <input
            type="text"
            placeholder="请输入用户名（唯一）"
            v-model="username"
            class="form-input"
            :class="{ 'is-error': usernameError }"
            @blur="validateUsername"
          />
          <span class="error-tip" v-if="usernameError">{{ usernameError }}</span>
        </div>

        <div class="form-group">
          <label class="form-label">邮箱</label>
          <input
            type="email"
            placeholder="请输入邮箱地址"
            v-model="email"
            class="form-input"
            :class="{ 'is-error': emailError }"
            @blur="validateEmail"
          />
          <span class="error-tip" v-if="emailError">{{ emailError }}</span>
        </div>

        <div class="form-actions">
          <button
            type="submit"
            class="btn btn-primary"
            :disabled="isLoading"
          >
            {{ isLoading ? '注册中...' : '立即注册' }}
          </button>
        </div>

        <div class="form-footer">
          已有账号？<router-link to="/" class="login-link">去登录</router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
/* eslint-disable vue/multi-word-component-names */
export default {
  name: "Register",
  data() {
    return {
      username: '',
      email: '',
      usernameError: '',
      emailError: '',
      isLoading: false,
    }
  },
  methods: {
    // 验证用户名
    validateUsername() {
      if (!this.username.trim()) {
        this.usernameError = '请输入用户名';
        return false;
      }
      if (this.username.length < 2) {
        this.usernameError = '用户名至少2个字符';
        return false;
      }
      if (this.username.length > 20) {
        this.usernameError = '用户名不能超过20个字符';
        return false;
      }
      // 检查是否包含特殊字符（只允许字母、数字、下划线）
      if (!/^[a-zA-Z0-9_\u4e00-\u9fa5]+$/.test(this.username)) {
        this.usernameError = '用户名只能包含字母、数字、中文或下划线';
        return false;
      }
      this.usernameError = '';
      return true;
    },

    // 验证邮箱
    validateEmail() {
      if (!this.email.trim()) {
        this.emailError = '请输入邮箱地址';
        return false;
      }
      // 简单的邮箱格式验证
      const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
      if (!emailRegex.test(this.email)) {
        this.emailError = '请输入正确的邮箱格式（如: example@qq.com）';
        return false;
      }
      this.emailError = '';
      return true;
    },

    // 处理注册
    async handleRegister() {
      // 前端验证
      const isUsernameValid = this.validateUsername();
      const isEmailValid = this.validateEmail();

      if (!isUsernameValid || !isEmailValid) {
        this.$message.warning('请完善注册信息');
        return;
      }

      this.isLoading = true;

      try {
        const res = await this.$axios({
          url: '/users/register',
          method: 'post',
          data: {
            username: this.username.trim(),
            email: this.email.trim()
          }
        });

        if (res.data.code === 200) {
          this.$message.success('注册成功！请登录');
          // 跳转到登录页
          setTimeout(() => {
            this.$router.push('/');
          }, 1500);
        } else {
          this.$message.error(res.data.msg || '注册失败');
          // 如果用户名已存在，高亮用户名输入框
          if (res.data.msg && res.data.msg.includes('用户名')) {
            this.usernameError = res.data.msg;
          }
          // 如果邮箱已存在，高亮邮箱输入框
          if (res.data.msg && res.data.msg.includes('邮箱')) {
            this.emailError = res.data.msg;
          }
        }
      } catch (error) {
        console.error('注册请求失败:', error);
        this.$message.error('网络异常，请稍后重试');
      } finally {
        this.isLoading = false;
      }
    }
  }
}
</script>

<style scoped>
/* 页面整体布局 - 与Login.vue保持一致 */
.register-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f8fafc;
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
  width: 500px;
  height: 500px;
  background: #818cf8;
  top: -150px;
  right: -100px;
}
.bg-shape-2 {
  width: 400px;
  height: 400px;
  background: #38bdf8;
  bottom: -100px;
  left: -100px;
}

/* 注册卡片容器 */
.register-container {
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

/* 返回链接 */
.back-link {
  margin-bottom: 20px;
}
.back-link a {
  color: #64748b;
  text-decoration: none;
  font-size: 14px;
  transition: color 0.2s;
}
.back-link a:hover {
  color: #6366f1;
}

/* 头部 */
.register-header {
  text-align: center;
  margin-bottom: 35px;
}
.register-title {
  color: #1e293b;
  font-size: 28px;
  font-weight: 700;
  margin: 0 0 8px 0;
  letter-spacing: 0.5px;
}
.register-subtitle {
  color: #64748b;
  font-size: 14px;
  margin: 0;
}

/* 表单样式 */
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
.form-input:focus {
  border-color: #6366f1;
  outline: none;
  background: #ffffff;
  box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.12);
}
.form-input.is-error {
  border-color: #ef4444;
  box-shadow: 0 0 0 4px rgba(239, 68, 68, 0.1);
}
.form-input.is-error:focus {
  box-shadow: 0 0 0 4px rgba(239, 68, 68, 0.15);
}

/* 错误提示 */
.error-tip {
  display: block;
  color: #ef4444;
  font-size: 12px;
  margin-top: 6px;
  padding-left: 4px;
}

/* 按钮 */
.form-actions {
  margin-top: 30px;
}
.btn {
  width: 100%;
  padding: 14px;
  border: none;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  letter-spacing: 0.5px;
}
.btn-primary {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff;
  box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
}
.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(99, 102, 241, 0.45);
}
.btn-primary:active:not(:disabled) {
  transform: translateY(0);
}
.btn-primary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

/* 底部链接 */
.form-footer {
  text-align: center;
  margin-top: 20px;
  color: #64748b;
  font-size: 14px;
}
.login-link {
  color: #6366f1;
  text-decoration: none;
  font-weight: 600;
  margin-left: 4px;
}
.login-link:hover {
  text-decoration: underline;
}

/* 响应式 */
@media (max-width: 480px) {
  .register-container {
    padding: 35px 25px;
  }
  .register-title {
    font-size: 24px;
  }
}
</style>