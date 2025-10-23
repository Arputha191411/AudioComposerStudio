# 🔧 Base Path Configuration Guide - Fix ERR_TOO_MANY_REDIRECTS

## ❌ **The Problem:**
Setting `base: '/ram97/'` in Vite config causes **ERR_TOO_MANY_REDIRECTS** in development mode.

## ✅ **Solution Applied:**

### **Conditional Base Path (Recommended)**
```javascript
// vite.config.js
export default defineConfig(({ mode }) => ({
  base: mode === 'production' ? '/ram97/' : '/',  // Only use /ram97/ in production
  plugins: [react()],
  // ... rest of config
}))
```

**How it works:**
- 🚀 **Development mode**: Uses `/` (root) - no redirect issues
- 🏗️ **Production build**: Uses `/ram97/` - works with your server setup

---

## 🛠 **Alternative Solutions:**

### **Option 1: Environment Variable Approach**
```javascript
// vite.config.js
export default defineConfig({
  base: process.env.NODE_ENV === 'production' ? '/ram97/' : '/',
  // ... rest of config
})
```

### **Option 2: Completely Remove Base Path**
If you don't need the base path in development:
```javascript
// vite.config.js
export default defineConfig({
  // base: '/ram97/', // Comment out or remove
  plugins: [react()],
  // ... rest of config
})
```

### **Option 3: Server Proxy Configuration**
If you need `/ram97/` in development too:
```javascript
// vite.config.js
export default defineConfig({
  base: '/ram97/',
  plugins: [react()],
  server: {
    // ... existing config
    proxy: {
      '/ram97/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/ram97/, '')
      }
    }
  }
})
```

---

## 🌐 **Production Deployment:**

When you build for production with `/ram97/` base path:

```bash
# Build with production base path
npm run build
# Result: All assets will be prefixed with /ram97/
```

### **Nginx Configuration for `/ram97/`:**
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location /ram97/ {
        alias /path/to/your/dist/;
        try_files $uri $uri/ /ram97/index.html;
        
        # Handle API requests
        location /ram97/api/ {
            proxy_pass http://localhost:5000/api/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
```

---

## 🧪 **Testing:**

### **Development (Local):**
```bash
npm run dev
# Should work at: http://localhost:5173
# No /ram97/ prefix needed
```

### **Production Build:**
```bash
npm run build
npm run preview
# Assets will have /ram97/ prefix when deployed
```

---

## 🎯 **Why This Happens:**

1. **Development Server**: Vite dev server expects to serve from root `/`
2. **Base Path Conflict**: When base is `/ram97/`, Vite tries to redirect all requests
3. **Infinite Loop**: Browser keeps getting redirected between `/` and `/ram97/`

The conditional approach solves this by:
- ✅ **Development**: Clean root path `/` - no conflicts
- ✅ **Production**: Proper base path `/ram97/` for deployment
- ✅ **Best of Both**: No redirect loops, proper deployment path

---

## 🚀 **Current Status:**

Your Vite config now uses:
- **Development mode**: `base: '/'` (works locally)
- **Production mode**: `base: '/ram97/'` (works on server)

**Result**: No more ERR_TOO_MANY_REDIRECTS! 🎉