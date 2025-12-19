# 日志查看指南

## 📋 快速查看日志

### 方法 1: 使用日志查看脚本（推荐）

```bash
cd /home/nile/data/detect_llm

# 查看所有日志
./view_logs.sh

# 只查看后端日志
./view_logs.sh backend

# 只查看前端日志
./view_logs.sh frontend

# 实时跟踪日志（类似 tail -f）
./view_logs.sh follow
```

### 方法 2: 直接查看日志文件

```bash
# 后端日志
cat /tmp/claude/-home-nile-data-detect-llm/tasks/b701e02.output

# 前端日志
cat /tmp/claude/-home-nile-data-detect-llm/tasks/bb378a4.output
```

### 方法 3: 实时监控日志

```bash
# 后端实时日志
tail -f /tmp/claude/-home-nile-data-detect-llm/tasks/b701e02.output

# 前端实时日志
tail -f /tmp/claude/-home-nile-data-detect-llm/tasks/bb378a4.output

# 同时监控两个日志（在两个终端窗口中）
# 终端 1:
tail -f /tmp/claude/-home-nile-data-detect-llm/tasks/b701e02.output

# 终端 2:
tail -f /tmp/claude/-home-nile-data-detect-llm/tasks/bb378a4.output
```

## 📊 当前日志内容

### 后端日志 (http://localhost:8000)
```
> mock-backend@1.0.0 start
> node server.js

Mock backend server running on http://localhost:8000
API available at http://localhost:8000/api/v1
```

### 前端日志 (http://localhost:5173)
```
> llm-detector-frontend@1.0.0 dev
> vite

VITE v5.4.21  ready in 244 ms

➜  Local:   http://localhost:5173/
➜  Network: http://192.168.198.128:5173/
```

## 🔍 查看 API 请求日志

当你在浏览器中使用应用时，可以通过以下方式查看 API 请求：

### 浏览器开发者工具

1. 打开 http://localhost:5173
2. 按 F12 打开开发者工具
3. 切换到 "Network"（网络）标签
4. 输入文本并点击 "Analyze Text"
5. 查看 API 请求：
   - 请求 URL: `http://localhost:8000/api/v1/detect`
   - 请求方法: POST
   - 请求体: JSON 格式的文本数据
   - 响应: 检测结果的 JSON 数据

### 使用 curl 查看 API 响应

```bash
# 测试检测端点
curl -X POST http://localhost:8000/api/v1/detect \
  -H "Content-Type: application/json" \
  -d '{"text": "这是一段测试文本。AI 可以生成类似人类的文本。"}' \
  | python3 -m json.tool

# 查看健康状态
curl http://localhost:8000/api/v1/health | python3 -m json.tool

# 查看可用模型
curl http://localhost:8000/api/v1/models | python3 -m json.tool
```

## 📁 日志文件位置

| 服务 | 日志文件路径 | 任务 ID |
|------|-------------|---------|
| 后端 Mock Server | `/tmp/claude/-home-nile-data-detect-llm/tasks/b701e02.output` | b701e02 |
| 前端 Vite Server | `/tmp/claude/-home-nile-data-detect-llm/tasks/bb378a4.output` | bb378a4 |

## 🔧 调试技巧

### 1. 检查服务器是否运行

```bash
# 检查后端进程
ps aux | grep "node server.js"

# 检查前端进程
ps aux | grep "vite"

# 检查端口占用
lsof -i :8000  # 后端
lsof -i :5173  # 前端
```

### 2. 查看最新的 N 行日志

```bash
# 查看后端最新 20 行
tail -n 20 /tmp/claude/-home-nile-data-detect-llm/tasks/b701e02.output

# 查看前端最新 20 行
tail -n 20 /tmp/claude/-home-nile-data-detect-llm/tasks/bb378a4.output
```

### 3. 搜索日志中的错误

```bash
# 在后端日志中搜索 error
grep -i error /tmp/claude/-home-nile-data-detect-llm/tasks/b701e02.output

# 在前端日志中搜索 error
grep -i error /tmp/claude/-home-nile-data-detect-llm/tasks/bb378a4.output
```

### 4. 清空日志重新开始

```bash
# 清空后端日志
> /tmp/claude/-home-nile-data-detect-llm/tasks/b701e02.output

# 清空前端日志
> /tmp/claude/-home-nile-data-detect-llm/tasks/bb378a4.output
```

## 🚨 常见问题排查

### 问题 1: 后端无响应

```bash
# 查看后端日志中的错误
./view_logs.sh backend

# 检查后端是否在运行
curl http://localhost:8000/api/v1/health

# 如果不运行，重启后端
cd /home/nile/data/detect_llm/mock-backend
npm start &
```

### 问题 2: 前端加载失败

```bash
# 查看前端日志
./view_logs.sh frontend

# 检查前端是否可访问
curl -I http://localhost:5173

# 如果不运行，重启前端
cd /home/nile/data/detect_llm/frontend
npm run dev &
```

### 问题 3: CORS 错误

如果在浏览器控制台看到 CORS 错误：

```bash
# 检查后端 CORS 配置
grep -A 5 "cors" /home/nile/data/detect_llm/mock-backend/server.js

# 应该看到：
# app.use(cors());
```

### 问题 4: API 请求失败

```bash
# 使用 curl 测试 API
curl -X POST http://localhost:8000/api/v1/detect \
  -H "Content-Type: application/json" \
  -d '{"text": "测试文本"}' \
  -v  # -v 显示详细信息
```

## 📈 监控性能

### 实时监控 API 响应时间

在浏览器开发者工具的 Network 标签中：
1. 找到 `/api/v1/detect` 请求
2. 查看 "Time" 列显示的响应时间
3. 点击请求查看详细的时间分解：
   - Waiting (TTFB): 等待服务器响应的时间
   - Content Download: 下载响应内容的时间

### 查看内存使用

```bash
# 查看 Node.js 进程内存使用
ps aux | grep "node server.js" | awk '{print $4 "% - " $11}'

# 查看 Vite 进程内存使用
ps aux | grep "vite" | awk '{print $4 "% - " $11}'
```

## 💡 实用技巧

### 同时查看两个日志（分屏）

使用 `tmux` 或 `screen`：

```bash
# 使用 tmux
tmux new-session \; \
  send-keys 'tail -f /tmp/claude/-home-nile-data-detect-llm/tasks/b701e02.output' C-m \; \
  split-window -h \; \
  send-keys 'tail -f /tmp/claude/-home-nile-data-detect-llm/tasks/bb378a4.output' C-m \;
```

### 将日志保存到文件

```bash
# 保存当前所有日志
./view_logs.sh > logs_$(date +%Y%m%d_%H%M%S).txt

# 持续保存日志
./view_logs.sh follow | tee logs_realtime.txt
```

### 高亮显示关键词

```bash
# 高亮显示 error 和 warning
tail -f /tmp/claude/-home-nile-data-detect-llm/tasks/b701e02.output | \
  grep --color=always -E "error|warning|$"
```

## 📞 获取帮助

如果遇到问题：

1. 首先查看日志：`./view_logs.sh`
2. 检查服务器状态
3. 查看 TESTING_REPORT.md 中的已知问题
4. 查看 README.md 中的故障排除部分

---

**提示**: 日志文件会在每次重启服务器时被覆盖。如需保留历史日志，请在重启前备份。
