# Sistema de Registro de Clientes

Uma aplicação Full-Stack completa para gerenciamento de clientes (CRUD).
Demonstra a integração entre um frontend moderno e um backend RESTful em Python.

## Tecnologias

### Backend
- **Python**: Linguagem principal.
- **Flask**: Framework web leve para a API.
- **SQLite**: Banco de dados relacional (arquivo local).

### Frontend
- **HTML/CSS/JS**: Interface do usuário.
- **Fetch API**: Comunicação assíncrona com o backend.

## Funcionalidades

- **Cadastro**: Inserção de novos clientes com validação.
- **Listagem**: Visualização de todos os registros.
- **Edição/Exclusão**: Gerenciamento de dados existentes.

## Como rodar

1. Entre na pasta `backend` e instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
2. Inicie o servidor:
   ```bash
   python app.py
   ```
3. Abra o `frontend/index.html` (ou acesse a rota indicada pelo Flask, geralmente localhost:5000).
