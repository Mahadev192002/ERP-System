# ============================================================
# frontend/Dockerfile - React Frontend
# ============================================================
# Stage 1: Build React app
# Stage 2: Serve with Nginx (lightweight web server)

# --- Stage 1: Build ---
FROM node:18-alpine AS builder

WORKDIR /app

# Copy package files first (Docker cache optimization)
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm install --legacy-peer-deps

# Copy source code
COPY . .

# Build the production React app (creates /app/build folder)
RUN npm run build

# --- Stage 2: Serve with Nginx ---
FROM nginx:alpine

# Copy built React app to Nginx's serve directory
COPY --from=builder /app/build /usr/share/nginx/html

# Copy custom Nginx config (handles React Router client-side routing)
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
