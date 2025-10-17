const db = require('../database');
const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');

function signToken(payload) {
  const secret = process.env.JWT_SECRET;
  const expiresIn = process.env.JWT_EXPIRES || '1h';
  return jwt.sign(payload, secret, { expiresIn });
}

exports.login = async (req, res) => {
  const { email, password } = req.body;
  if (!email || !password) {
    return res.status(400).json({ message: 'Email và mật khẩu là bắt buộc' });
  }
  try {
    const userSql = 'SELECT id, email, password_hash, is_active FROM auth.users WHERE email = $1';
    const { rows } = await db.query(userSql, [email]);
    if (rows.length === 0) {
      return res.status(401).json({ message: 'Sai email hoặc mật khẩu' });
    }
    const user = rows[0];
    if (!user.is_active) {
      return res.status(403).json({ message: 'Tài khoản đã bị khóa' });
    }
    const ok = await bcrypt.compare(password, user.password_hash);
    if (!ok) {
      return res.status(401).json({ message: 'Sai email hoặc mật khẩu' });
    }
    const roleSql = `
      SELECT r.name AS role
      FROM auth.user_roles ur
      JOIN auth.roles r ON r.id = ur.role_id
      WHERE ur.user_id = $1
    `;
    const { rows: roleRows } = await db.query(roleSql, [user.id]);
    const roles = roleRows.map(r => r.role);
    const token = signToken({ sub: user.id, email: user.email, roles });
    return res.status(200).json({ accessToken: token });
  } catch (err) {
    return res.status(500).json({ message: 'Lỗi đăng nhập', error: err.message });
  }
};

exports.me = async (req, res) => {
  // req.user được gắn từ middleware authenticateJWT
  return res.status(200).json({ id: req.user.sub, email: req.user.email, roles: req.user.roles });
};


