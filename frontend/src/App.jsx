import React, { useEffect, useState } from 'react';
import { api } from './api.js';

const emptyCurriculo = {
  title: '',
  nome: '',
  email: '',
  telefone: '',
  resumo: '',
  experiencia: '',
  educacao: '',
  habilidades: '',
  linkedin: '',
  github: ''
};

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || '');
  const [user, setUser] = useState(null);
  const [curriculos, setCurriculos] = useState([]);
  const [form, setForm] = useState({ ...emptyCurriculo });
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [alert, setAlert] = useState({ type: '', message: '' });

  useEffect(() => {
    if (!token) return;
    loadUserAndData();
  }, [token]);

  const loadUserAndData = async () => {
    try {
      setLoading(true);
      const me = await api.me(token);
      setUser(me);
      const list = await api.listCurriculos(token);
      setCurriculos(list);
    } catch (err) {
      setAlert({ type: 'error', message: err.message });
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (event) => {
    event.preventDefault();
    const payload = {
      name: event.target.name.value,
      email: event.target.email.value,
      password: event.target.password.value
    };

    try {
      setLoading(true);
      await api.register(payload);
      setAlert({ type: 'success', message: 'Cadastro feito! Agora faca login.' });
      event.target.reset();
    } catch (err) {
      setAlert({ type: 'error', message: err.message });
    } finally {
      setLoading(false);
    }
  };

  const handleLogin = async (event) => {
    event.preventDefault();
    const payload = {
      email: event.target.email.value,
      password: event.target.password.value
    };

    try {
      setLoading(true);
      const data = await api.login(payload);
      localStorage.setItem('token', data.token);
      setToken(data.token);
      setUser(data.user);
      setAlert({ type: 'success', message: 'Login realizado!' });
      event.target.reset();
    } catch (err) {
      setAlert({ type: 'error', message: err.message });
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = async () => {
    try {
      await api.logout(token);
    } catch (err) {
      // ignore
    }
    localStorage.removeItem('token');
    setToken('');
    setUser(null);
    setCurriculos([]);
    setForm({ ...emptyCurriculo });
    setEditingId(null);
  };

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSave = async (event) => {
    event.preventDefault();
    try {
      setLoading(true);
      if (editingId) {
        await api.updateCurriculo(token, editingId, form);
        setAlert({ type: 'success', message: 'Curriculo atualizado.' });
      } else {
        await api.createCurriculo(token, form);
        setAlert({ type: 'success', message: 'Curriculo criado.' });
      }
      const list = await api.listCurriculos(token);
      setCurriculos(list);
      setForm({ ...emptyCurriculo });
      setEditingId(null);
    } catch (err) {
      setAlert({ type: 'error', message: err.message });
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (curriculo) => {
    setEditingId(curriculo.id);
    setForm({
      title: curriculo.title || '',
      nome: curriculo.nome || '',
      email: curriculo.email || '',
      telefone: curriculo.telefone || '',
      resumo: curriculo.resumo || '',
      experiencia: curriculo.experiencia || '',
      educacao: curriculo.educacao || '',
      habilidades: curriculo.habilidades || '',
      linkedin: curriculo.linkedin || '',
      github: curriculo.github || ''
    });
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Remover este curriculo?')) return;
    try {
      setLoading(true);
      await api.deleteCurriculo(token, id);
      setCurriculos((prev) => prev.filter((item) => item.id !== id));
      setAlert({ type: 'success', message: 'Curriculo removido.' });
    } catch (err) {
      setAlert({ type: 'error', message: err.message });
    } finally {
      setLoading(false);
    }
  };

  const handleCancelEdit = () => {
    setEditingId(null);
    setForm({ ...emptyCurriculo });
  };

  return (
    <div className="app">
      <header>
        <div>
          <h1>Plataforma de Curriculos</h1>
          <p>Cadastre, organize e atualize seus curriculos em um so lugar.</p>
        </div>
        {user ? (
          <div className="badge">
            {user.name} ({user.email})
            <button className="ghost" onClick={handleLogout}>Sair</button>
          </div>
        ) : (
          <span className="badge">Acesso seguro</span>
        )}
      </header>

      {alert.message && (
        <div className={`alert ${alert.type === 'success' ? 'success' : ''}`}>
          {alert.message}
        </div>
      )}

      {!token ? (
        <div className="auth-grid">
          <form className="card" onSubmit={handleRegister}>
            <h2>Criar conta</h2>
            <label>Nome completo</label>
            <input name="name" required placeholder="Seu nome" />
            <label>Email</label>
            <input name="email" type="email" required placeholder="voce@email.com" />
            <label>Senha</label>
            <input name="password" type="password" required placeholder="Min. 8 caracteres" />
            <div className="actions">
              <button className="primary" type="submit" disabled={loading}>Cadastrar</button>
            </div>
          </form>
          <form className="card" onSubmit={handleLogin}>
            <h2>Entrar</h2>
            <label>Email</label>
            <input name="email" type="email" required placeholder="voce@email.com" />
            <label>Senha</label>
            <input name="password" type="password" required placeholder="Min. 8 caracteres" />
            <div className="actions">
              <button className="primary" type="submit" disabled={loading}>Login</button>
            </div>
          </form>
        </div>
      ) : (
        <div className="layout">
          <form className="card" onSubmit={handleSave}>
            <h2>{editingId ? 'Editar curriculo' : 'Novo curriculo'}</h2>
            <div className="form-grid">
              <div>
                <label>Titulo</label>
                <input name="title" value={form.title} onChange={handleChange} required />
              </div>
              <div>
                <label>Nome</label>
                <input name="nome" value={form.nome} onChange={handleChange} required />
              </div>
              <div>
                <label>Email</label>
                <input name="email" type="email" value={form.email} onChange={handleChange} required />
              </div>
              <div>
                <label>Telefone</label>
                <input name="telefone" value={form.telefone} onChange={handleChange} />
              </div>
              <div className="full">
                <label>Resumo</label>
                <textarea name="resumo" value={form.resumo} onChange={handleChange} />
              </div>
              <div className="full">
                <label>Experiencia</label>
                <textarea name="experiencia" value={form.experiencia} onChange={handleChange} />
              </div>
              <div className="full">
                <label>Educacao</label>
                <textarea name="educacao" value={form.educacao} onChange={handleChange} />
              </div>
              <div className="full">
                <label>Habilidades</label>
                <textarea name="habilidades" value={form.habilidades} onChange={handleChange} />
              </div>
              <div>
                <label>LinkedIn</label>
                <input name="linkedin" value={form.linkedin} onChange={handleChange} />
              </div>
              <div>
                <label>GitHub</label>
                <input name="github" value={form.github} onChange={handleChange} />
              </div>
            </div>
            <div className="actions">
              <button className="primary" type="submit" disabled={loading}>
                {editingId ? 'Salvar alteracoes' : 'Criar curriculo'}
              </button>
              {editingId && (
                <button className="ghost" type="button" onClick={handleCancelEdit}>Cancelar</button>
              )}
            </div>
          </form>

          <div className="card">
            <h2>Meus curriculos</h2>
            {curriculos.length === 0 ? (
              <p>Nenhum curriculo cadastrado ainda.</p>
            ) : (
              <div className="list">
                {curriculos.map((curriculo) => (
                  <div className="curriculo-item" key={curriculo.id}>
                    <div>
                      <h3>{curriculo.title}</h3>
                      <div className="curriculo-meta">
                        {curriculo.nome} - {curriculo.email}
                      </div>
                    </div>
                    <div className="curriculo-actions">
                      <button className="ghost" onClick={() => handleEdit(curriculo)}>Editar</button>
                      <button className="danger" onClick={() => handleDelete(curriculo.id)}>Excluir</button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

