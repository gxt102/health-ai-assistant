<template>
  <div class="chat-app">
    <!-- 左侧历史记录栏 -->
    <aside class="chat-sidebar">
      <div class="sidebar-header">
        智能查询助手
        <!-- 退出登录按钮（侧边栏） -->
        <button class="logout-btn-sidebar" @click="handleLogout" title="退出登录">
          <span>退出</span>
        </button>
      </div>

      <!-- 新建对话按钮 -->
      <div class="new-chat-btn" @click="createNewChat">
        + 新建对话
      </div>

      <div class="history-list">
        <div
          v-for="(item, index) in historyList"
          :key="index"
          class="history-item"
          :class="{ active: item.id === activeHistoryId }"
          @click="switchChat(item.id)"
        >
          <span class="history-title">{{ item.title || item.question || '新对话' }}</span>
          <!-- 删除按钮 -->
          <button
            class="delete-btn"
            @click.stop="deleteHistory(item.id)"
            title="删除记录"
          >
            &times;
          </button>
        </div>
      </div>
    </aside>

    <!-- 右侧聊天主区域 -->
    <main class="chat-main">
      <!-- 顶部标题 -->
      <header class="chat-header">
        <h2>智能查询助手</h2>
        <!-- 用户信息和退出按钮 -->
        <div class="user-info">
          <span class="username">{{ username }}</span>
          <button class="logout-btn" @click="handleLogout">退出登录</button>
        </div>
      </header>

      <!-- 聊天消息列表 -->
      <div class="chat-messages" ref="messagesContainer">
        <div
          v-for="(msg, index) in messages"
          :key="index"
          class="message-row"
          :class="msg.role"
        >
          <div class="message-bubble">
            <!-- 使用全局配置的 markdown-it 进行渲染 -->
             <div v-html="$renderMarkdown(msg.content)"></div>
          </div>
        </div>
      </div>

      <!-- 底部输入表单 -->
      <div class="chat-input-area">
        <form @submit.prevent="chat">
          <input
            type="text"
            placeholder="请输入你的问题..."
            v-model="question"
            class="chat-input"
          >
          <button type="submit" class="send-btn">发送</button>
        </form>
      </div>
    </main>
  </div>
</template>

<script>
/* eslint-disable vue/multi-word-component-names */
export default {
  name: "Chat",
  data() {
    return {
      //问答消息内容
      messages: [],
      // 问题
      question: '',
      // 历史记录列表
      historyList: [],
      email: null,
      // 用户名
      username: '用户',
      // 当前点击的历史对话记录ID
      current_click_history_id: 0,
      activeHistoryId: null,
      nextHistoryId: 1,
      // 标记是否是新对话（还未保存到数据库）
      isNewChat: false,
      // 标记是否正在加载历史记录
      isLoading: false,
      // 防止重复提交
      isSending: false,
    }
  },
  created() {
    // 从 sessionStorage 获取用户名
    this.username = sessionStorage.getItem('username') || '用户';
    // 从 sessionStorage 获取邮箱
    this.email = sessionStorage.getItem('email') || '';
    if (this.email) {
      this.queryHistoryByEmail();  // 有邮箱才查询
    }
  },
  methods: {
    chat() {// agent版本的非流式对话
      if (this.isSending) {
        console.log('正在发送中，请勿重复点击');// 防止重复提交
        return;
      }
      this.isSending = true;

      let _this = this; // 保存vue的实例
      // 把用户输入的问题存入到新变量中，然后把用户输入的问题清空
      let myQuestion = _this.question;
      _this.question = '';
      // 判定myQuestion中的内容是否全是空白字符串，如果是就不执行问答
      if (!myQuestion.trim()) {
        _this.$message.warning("请输入内容");
        this.isSending = false;
        return;
      }

      // 判断是否是新对话（还未在数据库中创建记录）
      // 如果是新对话，先保存到数据库获取history_id，然后再发送消息
      if (this.isNewChat) {
        this.saveFirstMessageAndChat(myQuestion);
        return;
      }

      // 把用户输入的问题显示在页面上，先用一个占位符表示AI的回复（等待AI回复之后替换内容）
      this.messages.push({role: 'user', content: myQuestion});
      this.messages.push({role: 'assistant', content: 'AI正在努力的生成回复，请稍等~😉'});

      // 智能命名：如果是当前对话的第一条消息，则根据内容自动命名
      if (this.messages.length === 2 && this.activeHistoryId) {
        const currentHistory = this.historyList.find(h => h.id === this.activeHistoryId);
        if (currentHistory) {
          // 截取前10个字符作为标题，超出部分显示省略号
          currentHistory.title = myQuestion.trim().substring(0, 10) + (myQuestion.length > 10 ? '...' : '');
        }
      }

      // 【新增】发送消息后滚动到底部
      this.$nextTick(() => {
        const container = this.$refs.messagesContainer;
        if (container) container.scrollTop = container.scrollHeight;
      });

      // 构造SSE请求，并且处理流式数据
      // 创建封装参数的对象
      let params = new URLSearchParams({ question: myQuestion });
      let es = new EventSource('http://localhost:8000/chat/chatNoAgentStream?' + params);
      // 定义一个拼接结果的变量
      let s = "";
      // 设置es的监听事件
      // 1、当接收到消息触发执行
      es.onmessage = function (event) {
        console.log(event);
        let result = JSON.parse(event.data).content; // 提取服务器返回的数据内容，解析json数据为js对象
        //执行完成
        if (result === "[DONE]") { // 判断数据是否结束
          es.close(); // 关闭连接
          //  只在结束时保存一次   调用保存当前对话和结果
          _this.saveChatResult(myQuestion, s);//myQuestion:用户问题;s:AI回复
          // 【修复】释放锁
          _this.isSending = false;
          return;
        }
        s += result; // 拼接结果
        _this.messages[_this.messages.length-1].content = s; // 拼接的内容 --- 每次服务器返回的数据都拼接在这里

        // 【新增】流式更新时保持滚动到底部
        _this.$nextTick(() => {
          const container = _this.$refs.messagesContainer;
          if (container) container.scrollTop = container.scrollHeight;
        });
      };
      // 2、当接收到错误触发执行
      es.onerror = function (event) {
        console.log(event);
        _this.$message.error("与AI的连接异常，请稍后重试");
        es.close();
        // 【修复】释放锁
        _this.isSending = false;
      };
    },

    // 滚动到底部
    scrollToBottom() {
      this.$nextTick(() => {
        const container = this.$refs.messagesContainer;
        if (container) {
          container.scrollTop = container.scrollHeight;
        }
      });
    },

    // 切换历史记录方法
    switchChat(id) {
      // 如果点击的是当前激活的对话，不做任何操作
      if (id === this.activeHistoryId) {
        return;
      }

      // 更新当前激活的对话ID
      this.activeHistoryId = id;
      // 更新当前点击的历史对话记录ID
      this.current_click_history_id = id;
      // 标记这不是新对话
      this.isNewChat = false;
      // 清空当前消息，准备加载新内容
      this.messages = [];
      // 加载该对话的全部内容
      this.loadChatContent(id);
    },

    // 新建对话方法
    createNewChat() {
      // 清空当前聊天消息
      this.messages = [];
      // 生成临时ID（用于前端显示，不保存到数据库）
      const tempId = this.nextHistoryId++;
      // 添加到历史记录列表（临时显示）
      this.historyList.unshift({
        id: tempId,
        title: '新对话',
        question: '新对话',
        temp: true // 标记为临时记录
      });
      // 激活新对话
      this.activeHistoryId = tempId;
      // 标记为新对话
      this.isNewChat = true;
      // 新对话的parent_id为0
      this.current_click_history_id = 0;

      // 滚动到底部
      this.$nextTick(() => {
        this.scrollToBottom();
      });
    },

    // 加载当前用户的对话记录列表【左侧菜单栏】
    queryHistoryByEmail() {
      if (!this.email) {
        return;  // 没有邮箱不查询
      }
      this.isLoading = true;
      this.$axios({
        url: "history/queryHistoryByEmail",
        method: "get",
        params: {
          email: this.email
        }
      }).then(res => {
        this.isLoading = false;
        // 【修复】增加空值判断
        if (res && res.data && res.data.code === 200) {
          this.historyList = res.data.data || [];  //  赋值给 historyList
          // 如果有数据，默认激活第一条
          if (this.historyList.length > 0) {
            this.activeHistoryId = this.historyList[0].id;
            // 加载第一条对话的内容
            this.loadChatContent(this.activeHistoryId);
          } else {
            this.createNewChat(); //如果没有历史记录，自动创建一个新对话（但还未保存到数据库）
          }
        }
      }).catch(err => {
        this.isLoading = false;
        console.error('加载历史记录失败:', err);
      });
    },

    //对话记录保存
    saveChatResult(question, answer) {
      // 如果答案包含"AI正在生成回复..."，不保存
      if (answer && answer.includes('AI正在生成回复')) {
        console.log('跳过保存占位消息');
        return;
      }

      // 使用 current_click_history_id 作为 parent_id
      const parentId = this.current_click_history_id || 0;

      // 如果是新对话，current_click_history_id=0
      this.$axios({ // 访问服务器记录保存接口
        url: 'history/saveChatResult',
        method: 'post',
        data: JSON.stringify({
          question: question,
          answer: answer,
          parentId: parentId,
          email: this.email,
        }),
        // 把js对象转为json字符串，以json的格式传递给服务器
        headers: {
          'Content-Type': 'application/json'
        }
      }).then(res => {
        // 【修复】增加空值判断
        if (res && res.data && res.data.code === 200) {
          // 【修复】不再这里刷新历史列表，避免连锁反应导致重复创建对话
          // 标题更新在 chat 方法中已经做了
          console.log('保存成功');
        }
      }).catch(err => {
        console.error('保存对话失败:', err);
      });
    },

    // 根据选择的历史对话id查询全部对话记录   点击左侧菜单栏时调用，加载完整的对话内容
    loadChatContent(historyId) {
      if (!historyId) {
        return;
      }
      this.$axios({
        url: 'history/queryHistoryAllById',
        method: 'get',
        params: {
          historyId: historyId,
        }
      }).then(res => {
        // 【修复】增加空值判断
        if (res && res.data && res.data.code === 200) {
          this.messages = res.data.data || [];
          // 更新当前点击的历史对话记录ID
          this.current_click_history_id = historyId;
          // 标记这不是新对话
          this.isNewChat = false;
          this.scrollToBottom();
        }
      }).catch(err => {
        console.error('加载对话内容失败:', err);
        this.$message.error('加载对话内容失败');
      });
    },

    // 新对话的第一条消息：先保存到数据库，再发送    这是为了获取数据库生成的history_id
    saveFirstMessageAndChat(myQuestion) {
      let _this = this;
      // 先保存用户问题到数据库（parent_id = 0 表示新对话）
      this.$axios({
        url: 'history/saveChatResult',
        method: 'post',
        data: JSON.stringify({
          question: myQuestion,
          answer: '', // 【修复】不保存占位消息
          parentId: 0, // 【重要】新对话的parent_id为0
          email: this.email,
        }),
        headers: {
          'Content-Type': 'application/json'
        }
      }).then(res => {
        // 【修复】增加空值判断
        if (res && res.data && res.data.code === 200) {
          // 从响应中获取新创建的 history_id
          const newHistoryId = res.data.data?.history_id;
          if (newHistoryId) {
            _this.current_click_history_id = newHistoryId;
            _this.activeHistoryId = newHistoryId;
            console.log('新对话ID已更新:', newHistoryId);

            // 【修复】直接更新 historyList，不调用 queryHistoryByEmail 避免连锁反应
            _this.historyList = _this.historyList.filter(item => !item.temp);
            const title = myQuestion.trim().substring(0, 10) + (myQuestion.length > 10 ? '...' : '');
            const exists = _this.historyList.some(item => item.id === newHistoryId);
            if (!exists) {
              _this.historyList.unshift({
                id: newHistoryId,
                title: title,
                question: myQuestion,
              });
            }
          }

          // 标记新对话已创建
          _this.isNewChat = false;
          // 延迟一下，等历史记录加载完成后再发送消息
          setTimeout(() => {
            // 【修复】直接调用发送逻辑
            _this.sendMessageDirect(myQuestion);
          }, 300);
        } else {
          _this.$message.error('创建对话失败，请重试');
          // 【修复】释放锁
          _this.isSending = false;
        }
      }).catch(err => {
        console.error('保存第一条消息失败:', err);
        this.$message.error('创建对话失败，请重试');
        // 【修复】释放锁
        _this.isSending = false;
      });
    },

    // 新增直接发送消息的方法，提取 chat 中的核心发送逻辑
    sendMessageDirect(myQuestion) {
      let _this = this;

      // 把用户输入的问题显示在页面上，先用一个占位符表示AI的回复（等待AI回复之后替换内容）
      this.messages.push({role: 'user', content: myQuestion});
      this.messages.push({role: 'assistant', content: 'AI正在努力的生成回复，请稍等~😉'});

      // 智能命名：如果是当前对话的第一条消息，则根据内容自动命名
      if (this.messages.length === 2 && this.activeHistoryId) {
        const currentHistory = this.historyList.find(h => h.id === this.activeHistoryId);
        if (currentHistory) {
          // 截取前10个字符作为标题，超出部分显示省略号
          currentHistory.title = myQuestion.trim().substring(0, 10) + (myQuestion.length > 10 ? '...' : '');
        }
      }

      // 发送消息后滚动到底部
      this.$nextTick(() => {
        const container = this.$refs.messagesContainer;
        if (container) container.scrollTop = container.scrollHeight;
      });

      // 构造SSE请求，并且处理流式数据
      let params = new URLSearchParams({ question: myQuestion });
      let es = new EventSource('http://localhost:8000/chat/chatNoAgentStream?' + params);
      let s = "";

      es.onmessage = function (event) {
        console.log(event);
        let result = JSON.parse(event.data).content;
        if (result === "[DONE]") {
          es.close();
          _this.saveChatResult(myQuestion, s);
          // 释放锁
          _this.isSending = false;
          return;
        }
        s += result;
        _this.messages[_this.messages.length-1].content = s;
        _this.$nextTick(() => {
          const container = _this.$refs.messagesContainer;
          if (container) container.scrollTop = container.scrollHeight;
        });
      };

      es.onerror = function (event) {
        console.log(event);
        _this.$message.error("与AI的连接异常，请稍后重试");
        es.close();
        // 释放锁
        _this.isSending = false;
      };
    },

    // 删除历史记录方法
    deleteHistory(id) {
      // 确认删除
      this.$confirm('确定要删除此对话记录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        // 调用后端删除接口
        this.$axios({
          url: 'history/deleteHistory',
          method: 'delete',
          params: {
            historyId: id,
            email: this.email
          }
        }).then(res => {
          if (res && res.data && res.data.code === 200) {
            this.$message.success('删除成功');
            // 从列表中移除
            this.historyList = this.historyList.filter(item => item.id !== id);
            // 如果删除的是当前激活的对话
            if (this.activeHistoryId === id) {
              if (this.historyList.length > 0) {
                // 切换到第一条对话
                const firstId = this.historyList[0].id;
                this.activeHistoryId = firstId;
                this.current_click_history_id = firstId;
                this.isNewChat = false;
                this.loadChatContent(firstId);
              } else {
                // 如果没有对话了，创建一个新对话
                this.activeHistoryId = null;
                this.messages = [];
                this.current_click_history_id = 0;
                this.createNewChat();
              }
            }
          } else {
            this.$message.error(res?.data?.msg || '删除失败');
          }
        }).catch(err => {
          console.error('删除失败:', err);
          this.$message.error('删除失败');
        });
      }).catch(() => {
        // 用户取消删除
      });
    },

    // 退出登录方法
    handleLogout() {
      // 确认退出
      this.$confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        // 调用后端退出接口
        this.$axios({
          url: '/users/logout',
          method: 'post'
        }).then(() => {
          // 清除本地存储中的用户信息
          sessionStorage.removeItem('username');
          sessionStorage.removeItem('email');
          this.$message.success('已退出登录');
          // 跳转到登录页
          setTimeout(() => {
            this.$router.push('/');
          }, 500);
        }).catch(() => {
          // 即使接口调用失败，也清除本地存储
          sessionStorage.removeItem('username');
          sessionStorage.removeItem('email');
          this.$message.success('已退出登录');
          setTimeout(() => {
            this.$router.push('/');
          }, 500);
        });
      }).catch(() => {
        // 用户取消退出
      });
    },
  },
  mounted() {
    // 确保进入页面时加载历史记录
    if (this.email) {
      this.queryHistoryByEmail();
    }
  },
  beforeDestroy() {
    // 清理工作
  },
}
</script>

<style scoped>
/* 整体布局：左侧边栏 + 右侧主区域 */
.chat-app {
  display: flex;
  height: 100vh;
  font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
  color: #333;
}

/* 左侧历史记录栏 */
.chat-sidebar {
  width: 260px;
  background-color: #f0f2f5;
  border-right: 1px solid #e0e0e0;
  display: flex;
  flex-direction: column;
}
.sidebar-header {
  padding: 20px;
  font-size: 18px;
  font-weight: bold;
  color: #1a1a1a;
  border-bottom: 1px solid #e0e0e0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 侧边栏退出按钮 */
.logout-btn-sidebar {
  background: none;
  border: none;
  color: #999;
  font-size: 13px;
  cursor: pointer;
  padding: 4px 10px;
  border-radius: 4px;
  transition: all 0.2s;
}
.logout-btn-sidebar:hover {
  color: #e74c3c;
  background: #f5f5f5;
}

/* 新建对话按钮样式 */
.new-chat-btn {
  margin: 12px 10px;
  padding: 10px;
  background-color: #1a73e8;
  color: #fff;
  border-radius: 8px;
  text-align: center;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
}
.new-chat-btn:hover {
  background-color: #1557b0;
}

.history-list {
  flex: 1;
  overflow-y: auto;
  padding: 10px;
}
.history-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 15px;
  margin-bottom: 4px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  color: #555;
  transition: background 0.2s;
}
.history-title {
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.history-item:hover {
  background-color: #e4e6e9;
}
.history-item.active {
  background-color: #d9e2f3;
  color: #1a73e8;
  font-weight: 500;
}

/* 删除按钮样式 */
.delete-btn {
  background: none;
  border: none;
  font-size: 18px;
  color: #999;
  cursor: pointer;
  padding: 0 0 0 8px;
  line-height: 1;
  opacity: 0;
  transition: opacity 0.2s, color 0.2s;
}
.history-item:hover .delete-btn {
  opacity: 1;
}
.delete-btn:hover {
  color: #e74c3c;
}

/* 右侧聊天主区域 */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background-color: #ffffff;
}

/* 顶部标题 */
.chat-header {
  padding: 15px 25px;
  border-bottom: 1px solid #eee;
  background: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.chat-header h2 {
  margin: 0;
  font-size: 18px;
  color: #1a1a1a;
}

/* 用户信息和退出按钮 */
.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}
.username {
  font-size: 14px;
  color: #555;
  font-weight: 500;
}
.logout-btn {
  padding: 6px 16px;
  background: #f1f3f4;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 13px;
  color: #555;
  cursor: pointer;
  transition: all 0.2s;
}
.logout-btn:hover {
  background: #fee2e2;
  border-color: #fca5a5;
  color: #dc2626;
}

/* 聊天消息列表区 */
.chat-messages {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background-color: #f9fafb;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

/* 消息气泡样式 */
.message-row {
  display: flex;
  max-width: 70%;
}
.message-row.user {
  align-self: flex-end;
}
.message-row.assistant {
  align-self: flex-start;
}
.message-bubble {
  padding: 12px 16px;
  border-radius: 12px;
  font-size: 14px;
  line-height: 1.6;
  word-break: break-word;
}
/* 用户消息样式 */
.message-row.user .message-bubble {
  background-color: #1a73e8;
  color: #fff;
  border-bottom-right-radius: 4px;
}
/* AI消息样式 */
.message-row.assistant .message-bubble {
  background-color: #ffffff;
  color: #333;
  border: 1px solid #e5e7eb;
  border-bottom-left-radius: 4px;
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
}

/* Markdown 渲染内容样式重置 */
.message-bubble >>> p { margin: 0 0 8px 0; }
.message-bubble >>> p:last-child { margin-bottom: 0; }
.message-bubble >>> pre {
  background: #f3f4f6;
  padding: 10px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 8px 0;
}
.message-bubble >>> code {
  font-family: Consolas, Monaco, monospace;
  font-size: 13px;
}

/* 底部输入区域 */
.chat-input-area {
  padding: 15px 20px;
  background: #fff;
  border-top: 1px solid #eee;
}
.chat-input-area form {
  display: flex;
  gap: 10px;
}
.chat-input {
  flex: 1;
  padding: 12px 15px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  transition: border 0.2s;
}
.chat-input:focus {
  border-color: #1a73e8;
}
.send-btn {
  padding: 0 24px;
  background-color: #1a73e8;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: background 0.2s;
}
.send-btn:hover {
  background-color: #1557b0;
}
</style>