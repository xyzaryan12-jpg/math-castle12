/**
 * Serverless /api/scores/* handler (Vercel)
 */

const authService = require('../server/modules/authService');
const { requireAuth } = require('../server/middleware/authMiddleware');

async function handler(req, res) {
  // Parse JSON body
  if (req.method === 'POST') {
    try {
      req.body = JSON.parse(req.body);
    } catch {
      return res.status(400).json({ success: false, message: 'Invalid JSON' });
    }
  }

  const path = new URL(req.url, `http://${req.headers.host}`).pathname;

  // POST /scores/submit
  if (req.method === 'POST' && path === '/scores/submit') {
    return requireAuth(req, res, async () => {
      const { score } = req.body;
      if (typeof score !== 'number' || score < 0) {
        return res.status(400).json({ success: false, message: 'Invalid score' });
      }
      const updatedUser = authService.updateHighScore(req.user.username, score);
      res.json({
        success: true,
        message: score > updatedUser.highScore ? 'New high score!' : 'Score recorded.',
        highScore: updatedUser.highScore,
      });
    });
  }

  // GET /scores/me
  if (req.method === 'GET' && path === '/scores/me') {
    return requireAuth(req, res, async () => {
      const user = authService.getUser(req.user.username);
      res.json({ success: true, highScore: user.highScore });
    });
  }

  res.status(404).json({ success: false, message: 'Scores endpoint not found' });
}

// Wrapper for middleware compatibility
function requireAuth(req, res, next) {
  const authHeader = req.headers.authorization;
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return res.status(401).json({ success: false, message: 'Access token required.' });
  }
  const token = authHeader.slice(7);
  try {
    req.user = verifyAccessToken(token); // Assumes verifyAccessToken from authService
    return next();
  } catch (err) {
    return res.status(401).json({ success: false, message: 'Invalid token' });
  }
}

module.exports = { handler };
