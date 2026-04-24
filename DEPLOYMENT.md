# Deployment Guide

## GitHub Pages Deployment

### Prerequisites
- GitHub account
- Git installed locally
- Repository created on GitHub

### Step 1: Configure GitHub Pages

1. Push your code to GitHub:
```bash
git init
git add .
git commit -m "Initial commit: RoboForensics production frontend"
git branch -M gh-pages
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin gh-pages
```

2. Go to your repository on GitHub
3. Navigate to **Settings** > **Pages**
4. Under "Build and deployment":
   - Source: **Deploy from a branch**
   - Branch: **gh-pages** / **root**
5. Click **Save**

### Step 2: Build and Deploy

The project is already configured for GitHub Pages with:
- Base path set in `vite.config.ts`: `/delby-agents/`
- HashRouter for client-side routing
- `.nojekyll` file to prevent Jekyll processing

**To deploy updates:**

```bash
# Build the project
npm run build

# The dist/ folder contains your production build
# Copy contents to root or deploy using GitHub Actions
```

### Step 3: Automated Deployment (Recommended)

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to GitHub Pages

on:
  push:
    branches:
      - main

permissions:
  contents: read
  pages: write
  id-token: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: 18
          
      - name: Install dependencies
        run: npm ci
        
      - name: Build
        run: npm run build
        
      - name: Upload artifact
        uses: actions/upload-pages-artifact@v2
        with:
          path: './dist'
          
  deploy:
    needs: build
    runs-on: ubuntu-latest
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v2
```

Now every push to `main` will automatically build and deploy!

### Step 4: Update API URLs

For production, update the API URLs in your environment:

Create `.env.production`:
```env
VITE_API_URL=https://your-api-domain.com/api
VITE_WS_URL=wss://your-api-domain.com/ws
```

Or hardcode in `src/lib/api.ts`:
```typescript
const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://your-api.com/api'
const WS_BASE_URL = import.meta.env.VITE_WS_URL || 'wss://your-api.com'
```

### Troubleshooting

**Issue: 404 on refresh**
- Solution: HashRouter is already configured (no server-side routing needed)

**Issue: Assets not loading**
- Check the base path in `vite.config.ts` matches your repo name
- Current setting: `base: '/delby-agents/'`
- Update if your repo has a different name

**Issue: API not connecting**
- Update VITE_API_URL to point to your deployed backend
- Enable CORS on your API server:
  ```python
  from fastapi.middleware.cors import CORSMiddleware
  
  app.add_middleware(
      CORSMiddleware,
      allow_origins=["https://your-github-pages-url.com"],
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )
  ```

### Alternative Deployments

#### Vercel
```bash
npm install -g vercel
vercel --prod
```

#### Netlify
```bash
npm install -g netlify-cli
netlify deploy --prod --dir=dist
```

#### AWS S3 + CloudFront
```bash
# Build
npm run build

# Upload to S3
aws s3 sync dist/ s3://your-bucket-name --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation --distribution-id YOUR_DIST_ID --paths "/*"
```

## Backend Deployment

### Docker Deployment

**Build and run:**
```bash
cd python
docker build -t roboforensics-api .
docker run -p 8000:8000 -v $(pwd)/data:/app/data roboforensics-api
```

### Cloud Providers

#### Fly.io
```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Deploy
cd python
fly launch
fly deploy
```

#### Railway
```bash
# Install Railway CLI
npm install -g @railway/cli

# Deploy
railway login
railway init
railway up
```

#### Google Cloud Run
```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT_ID/roboforensics-api

# Deploy
gcloud run deploy roboforensics-api \
  --image gcr.io/PROJECT_ID/roboforensics-api \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

## Environment Variables

### Frontend
- `VITE_API_URL` - Backend API URL
- `VITE_WS_URL` - WebSocket URL

### Backend
- `MODEL_CHECKPOINT` - Path to model checkpoint
- `INCIDENT_DATABASE` - Path to incident database
- `PORT` - Server port (default: 8000)
- `CORS_ORIGINS` - Allowed CORS origins

## Performance Optimization

### Frontend
1. Enable compression (gzip/brotli) on your server
2. Set proper cache headers for static assets
3. Use CDN for asset delivery
4. Enable HTTP/2 or HTTP/3

### Backend
1. Use a production ASGI server (Gunicorn + Uvicorn)
2. Enable response compression
3. Set up connection pooling
4. Use Redis for caching
5. Deploy behind a load balancer

## Monitoring

### Frontend
- Google Analytics or Plausible
- Sentry for error tracking
- Lighthouse for performance monitoring

### Backend
- Prometheus + Grafana for metrics
- Sentry or Rollbar for error tracking
- DataDog or New Relic for APM

## SSL/TLS

For production, always use HTTPS:

### Let's Encrypt (Free)
```bash
sudo certbot --nginx -d your-domain.com
```

### Cloudflare (Free)
1. Add your domain to Cloudflare
2. Update nameservers
3. Enable "Always Use HTTPS"
4. Set SSL mode to "Full (strict)"

---

**Need help?** Contact support@delby.ai or open an issue on GitHub.
