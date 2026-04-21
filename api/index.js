const authHandler = require('./auth').handler;
const scoresHandler = require('./scores').handler;

module.exports = async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  const path = url.pathname;

  if (path.startsWith('/auth')) {
    return authHandler(req, res);
  }
  if (path.startsWith('/scores')) {
    return scoresHandler(req, res);
  }

  res.status(404).json({ success: false, message: 'API route not found' });
};
