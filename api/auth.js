/**
 * Serverless /api/auth/* handler (Vercel)
 */

const authService = require('../server/modules/authService');
const { requireAuth } = require('../server/middleware/authMiddleware');

async function handler(req, res) {
  // Simulate Express req.body from Vercel JSON
  if (req.method === 'POST' || req.method === 'PUT') {
    try {
      req.body = JSON.parse(req.body);
    } catch {
      return res.status(400).json({ success: false, message: 'Invalid JSON body' });
    }
  }

  // Cookies from Vercel headers
  req.cookies = {};
  const cookieHeader = req.headers.cookie;
  if (cookieHeader) {
    cookieHeader.split(';').forEach(cookie => {
      const [name, value] = cookie.trim().split('=');
      req.cookies[name] = value;
    });
  }

  const path = new URL(req.url, `http://${req.headers.host}`).pathname;

  // POST /auth/register
  if (req.method === 'POST' && path === '/auth/register') {
    try {
      const { username, email, password } = req.body;
      const result = await authService.register({ username, email, password });
      setRefreshCookie(res, result.refreshToken);
      return res.status(201).json({
        success: true,
        message: 'Registration successful!',
        user: result.user,
        accessToken: result.accessToken,
      });
    } catch (err) {
      return errorResponse(res, err);
    }
  }

  // POST /auth/login
  if (req.method === 'POST' && path === '/auth/login') {
    try {
      const { username, password } = req.body;
      const ip = req.headers['x-forwarded-for'] || req.headers['x-real-ip'] || req.ip || 'unknown';
      const result = await authService.login({ username, password, ip });
      setRefreshCookie(res, result.refreshToken);
      return res.json({
        success: true,
        message: 'Login successful!',
        user: result.user,
        accessToken: result.accessToken,
      });
    } catch (err) {
      return errorResponse(res, err);
    }
  }

  // ... (similar for refresh, logout, me, change-password, session - to be completed)

  return res.status(404).json({ success: false, message: 'Auth endpoint not found' });
}

function setRefreshCookie(res, token) {
  res.setHeader('Set-Cookie', `mc_refresh=${token}; HttpOnly; Secure; SameSite=Strict; Max-Age=${7*24*60*60}; Path=/`);
}

function errorResponse(res, err) {
  const status = err.status || 500;
  res.status(status).json({ success: false, message: err.message });
}

module.exports = { handler };
