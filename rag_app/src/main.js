// The Vue build version to load with the `import` command
// (runtime-only or standalone) has been set in webpack.base.conf with an alias.
import Vue from 'vue'
import App from './App'
import router from './router'

// element-ui配置
import ElementUI from 'element-ui';
import 'element-ui/lib/theme-chalk/index.css';

Vue.use(ElementUI);

Vue.config.productionTip = false

// 引入axios
import axios from 'axios'
// 配置服务器请求前缀
axios.defaults.baseURL = 'http://localhost:8000';
// 设置post请求数据格式
axios.defaults.headers.post['Content-Type'] = 'application/json'
// 设置put请求数据格式
axios.defaults.headers.put['Content-Type'] = 'application/json'
// 设置全局 axios 写法
Vue.prototype.$axios = axios

// ========== Markdown ==========
import marked from 'marked'
import DOMPurify from 'dompurify'

// marked 基础配置
marked.setOptions({
  breaks: true,    // 支持换行
  gfm: true,       // GitHub 风格
  smartLists: true,
  smartypants: false
})
function normalizeMarkdown(text) {
  return text
    .replace(/(#{1,6} )/g, '\n$1')
    .replace(/- /g, '\n- ')
}

// 全局 markdown 渲染方法
Vue.prototype.$renderMarkdown = function (text) {
  if (!text) return ''
  const rawHtml = marked(normalizeMarkdown(text))
  return DOMPurify.sanitize(rawHtml)
}

/* eslint-disable no-new */
new Vue({
  el: '#app',
  router,
   render: h => h(App)
})