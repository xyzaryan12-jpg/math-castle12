# Math Castle Vercel Deployment TODO

## Current Status
- Plan approved ✅
- TODO.md updated ✅

## Detailed Steps to Complete Deployment

### 1. Vercel CLI Authentication [ ]
   - Run `vercel login` (browser auth, generates token)

### 2. Install Dependencies & Local Build [ ]
   - `npm install`
   - `npm run build` (webpack to dist/)

### 3. Local Production Test [ ]
   - `npx vercel dev` (test at http://localhost:3000)
   - Verify: Game loads, API /api/auth & /api/scores work

### 4. Production Deploy [ ]
   - `vercel --prod` (deploys to vercel.app URL)
   - Set env vars in Vercel dashboard if needed (e.g., SESSION_SECRET)

### 5. Post-Deploy Verification [ ]
   - Test live URL: Auth/register, play game, scores persist
   - Update README.md with live URL

### 6. GitHub Repo (Optional) [ ]
   - `git init`
   - `git add .`
   - `git commit -m \"Initial Vercel-deployed commit\"`
   - `gh repo create math-castle --public --push`
   - Link Vercel project to GitHub for CI deploys

**Next:** Step 1 - `vercel login`
**Last Updated:** $(date)
