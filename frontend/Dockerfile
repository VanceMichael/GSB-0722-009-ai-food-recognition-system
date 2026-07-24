# 多阶段构建 - AI菜品识别系统前端
# 支持跨平台构建（ARM 和 X86）

# 第一阶段：构建阶段
FROM node:20-alpine AS builder

WORKDIR /app

# 设置镜像源
ENV npm_config_registry=https://registry.npmmirror.com

# 安装系统依赖
RUN apk add --no-cache python3 make g++

# 复制依赖文件
COPY package*.json ./

# 安装所有依赖（包括 devDependencies，构建需要 vite 等）
RUN npm install

# 复制源代码
COPY . .

# 构建应用
RUN npm run build

# 第二阶段：运行时阶段
FROM nginx:alpine AS runtime

WORKDIR /usr/share/nginx/html

# 设置时区
ENV TZ=Asia/Shanghai

# 安装必要的工具
RUN apk add --no-cache tzdata curl \
    && ln -snf /usr/share/zoneinfo/$TZ /etc/localtime \
    && echo $TZ > /etc/timezone

# 从构建阶段复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html

# 复制nginx配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 暴露端口
EXPOSE 80

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost/ || exit 1

# 启动nginx
CMD ["nginx", "-g", "daemon off;"]
