-- Auth schema and RBAC tables for JWT login
-- Run this after base schemas are created

-- 1) Schema
CREATE SCHEMA IF NOT EXISTS auth;

-- 2) Users table
CREATE TABLE IF NOT EXISTS auth.users (
  id            SERIAL PRIMARY KEY,
  email         TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  is_active     BOOLEAN NOT NULL DEFAULT TRUE,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3) Roles table
CREATE TABLE IF NOT EXISTS auth.roles (
  id   SERIAL PRIMARY KEY,
  name TEXT NOT NULL UNIQUE
);

-- 4) User-Roles mapping
CREATE TABLE IF NOT EXISTS auth.user_roles (
  user_id INTEGER NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  role_id INTEGER NOT NULL REFERENCES auth.roles(id) ON DELETE CASCADE,
  PRIMARY KEY (user_id, role_id)
);

-- 5) Indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON auth.users(email);
CREATE INDEX IF NOT EXISTS idx_user_roles_user ON auth.user_roles(user_id);
CREATE INDEX IF NOT EXISTS idx_user_roles_role ON auth.user_roles(role_id);

-- 6) Seed base roles (idempotent)
INSERT INTO auth.roles(name)
SELECT r FROM (VALUES ('reader'), ('editor'), ('admin')) AS t(r)
WHERE NOT EXISTS (SELECT 1 FROM auth.roles WHERE name = t.r);

-- Optional: Seed an admin user manually later via API to set a proper bcrypt hash
-- Example to insert a user (replace <bcrypt_hash>):
-- INSERT INTO auth.users(email, password_hash) VALUES ('admin@example.com', '<bcrypt_hash>')
--   ON CONFLICT (email) DO NOTHING;
-- INSERT INTO auth.user_roles(user_id, role_id)
--   SELECT u.id, r.id FROM auth.users u, auth.roles r
--   WHERE u.email='admin@example.com' AND r.name='admin'
--   ON CONFLICT DO NOTHING;


