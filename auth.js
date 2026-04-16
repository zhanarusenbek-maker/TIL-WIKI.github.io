/**
 * Тіл WIKI — Авторизация жүйесі (localStorage-based)
 */
'use strict';

const TilWikiAuth = (() => {
  const KEYS = {
    users:    'til-wiki-users',
    session:  'til-wiki-session',
    activity: 'til-wiki-activity'
  };

  /* ── Init: гарантируем существование admin аккаунта ── */
  function init() {
    let users = getUsers();
    if (!users.find(u => u.username === 'admin')) {
      users.push({
        id: 'USR-ADMIN',
        username: 'admin',
        password: 'admin',
        role: 'admin',
        name: 'Администратор',
        createdAt: new Date().toISOString()
      });
      _save(KEYS.users, users);
    }
  }

  /* ── Users ── */
  function getUsers() {
    try { return JSON.parse(localStorage.getItem(KEYS.users) || '[]'); }
    catch { return []; }
  }
  function _save(key, data) {
    localStorage.setItem(key, JSON.stringify(data));
  }

  /* ── Session ── */
  function getSession() {
    try { return JSON.parse(localStorage.getItem(KEYS.session)); }
    catch { return null; }
  }
  function setSession(user) {
    _save(KEYS.session, {
      id: user.id, username: user.username,
      role: user.role, name: user.name
    });
  }

  /* ── Login / Logout ── */
  function login(username, password) {
    const user = getUsers().find(u => u.username === username && u.password === password);
    if (user) { setSession(user); return user; }
    return null;
  }
  function logout() {
    localStorage.removeItem(KEYS.session);
    window.location.href = 'login.html';
  }

  /* ── Route guard ── */
  function requireAuth(role) {
    const s = getSession();
    if (!s) { window.location.href = 'login.html'; return null; }
    if (role && s.role !== role) {
      window.location.href = s.role === 'admin' ? 'admin.html' : 'index.html';
      return null;
    }
    return s;
  }

  /* ── Student CRUD ── */
  function createStudent(data) {
    const users = getUsers();
    if (users.find(u => u.username === data.username))
      return { ok: false, error: 'Бұл логин бар' };
    const s = {
      id: 'USR-' + Date.now(),
      username: data.username,
      password: data.password,
      role: 'student',
      name: data.name,
      diagnosis: data.diagnosis,
      diagnosisNote: data.diagnosisNote || '',
      createdAt: new Date().toISOString()
    };
    users.push(s);
    _save(KEYS.users, users);
    return { ok: true, student: s };
  }
  function deleteStudent(id) {
    _save(KEYS.users, getUsers().filter(u => u.id !== id));
  }

  /* ── Activity Log ── */
  function getActivity() {
    try { return JSON.parse(localStorage.getItem(KEYS.activity) || '[]'); }
    catch { return []; }
  }
  function logActivity(entry) {
    const s = getSession();
    if (!s) return;
    const logs = getActivity();
    logs.unshift({
      id: Date.now(),
      username: s.username,
      studentName: s.name,
      timestamp: new Date().toISOString(),
      ...entry
    });
    if (logs.length > 1000) logs.splice(1000);
    _save(KEYS.activity, logs);
  }
  function clearActivity() {
    _save(KEYS.activity, []);
  }

  init();

  return {
    getUsers, getSession, login, logout,
    requireAuth, createStudent, deleteStudent,
    getActivity, logActivity, clearActivity
  };
})();
