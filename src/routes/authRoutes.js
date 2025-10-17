const express = require('express');
const router = express.Router();
const { login, me } = require('../controllers/authController');
const { authenticateJWT } = require('../middleware/auth');

router.post('/auth/login', login);
router.get('/auth/me', authenticateJWT, me);

module.exports = router;


