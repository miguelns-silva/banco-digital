# 🏦 Casa da Moeda Real — Banco Digital

Sistema bancário digital desenvolvido em **Python** com **Programação Orientada a Objetos** e persistência em **PostgreSQL**. Simula as operações essenciais de um banco: cadastro de clientes, abertura de conta, login autenticado, depósitos, saques, transferências entre contas e consulta de extrato/saldo.

## ✨ Funcionalidades

- **Cadastro de cliente** com validação de nome, e-mail e CPF (incluindo cálculo real dos dígitos verificadores do CPF)
- **Criação de conta** vinculada a um cliente já cadastrado, com geração automática de número de conta único
- **Sistema de login** por CPF e senha, com até 3 tentativas antes de bloquear a operação
- **Depósito** e **saque**, com validação de valores e (no saque) confirmação de senha
- **Transferência entre contas**, com verificação de saldo, confirmação do nome do destinatário antes de concluir, e rollback automático em caso de falha
- **Consulta de saldo** e **extrato** (histórico de transações)
- Senhas armazenadas com hash **SHA-256** (nunca em texto puro)
- Valores monetários tratados com **Decimal**, evitando erros de arredondamento comuns com `float`
- Tratamento de erros para entradas inválidas, dados duplicados (CPF/e-mail) e falhas de conexão com o banco

## 🛠️ Tecnologias

- **Python 3.13**
- **PostgreSQL** (via `psycopg2`)
- **python-dotenv** — variáveis de ambiente para proteger credenciais do banco
- **Rich** — interface de terminal estilizada (painéis e formatação)
- **hashlib** — hash de senhas (SHA-256)
- **decimal** — precisão em valores monetários

## 📂 Estrutura do banco de dados

O sistema utiliza três tabelas principais:

- `clientes` — dados pessoais (nome, CPF, e-mail, data de nascimento)
- `contas` — dados da conta bancária (vinculada a um cliente, com saldo e senha em hash)
- `transacoes` — histórico de movimentações (depósitos, saques e transferências)

## 🚀 Como executar

1. Clone o repositório:
   ```bash
   git clone https://github.com/miguelns-silva/banco-digital.git
   cd banco-digital
   ```

2. Instale as dependências:
   ```bash
   pip install psycopg2 python-dotenv rich
   ```

3. Crie um banco PostgreSQL e as tabelas necessárias (`clientes`, `contas`, `transacoes`).

4. Crie um arquivo `.env` na raiz do projeto com suas credenciais:
   ```
   DB_HOST=localhost
   DB_NAME=banco_digital
   DB_USER=postgres
   DB_PASSWORD=sua_senha
   ```

5. Execute o programa:
   ```bash
   python banco.py
   ```

## 🔒 Segurança

- Senhas nunca são armazenadas em texto puro — apenas o hash SHA-256
- Credenciais do banco de dados ficam em variáveis de ambiente (`.env`), fora do controle de versão
- Validação matemática real de CPF (dígitos verificadores), não apenas formato
- Tentativas de login e de senha limitadas, evitando tentativas ilimitadas de acesso

## 📌 Status do projeto

O núcleo do sistema está completo e testado: cadastro, criação de conta, login, depósito, saque, transferência, consulta de saldo e extrato. Melhorias futuras possíveis incluem relatórios com Pandas, limite diário de transferência e bloqueio temporário de conta após tentativas excessivas.

---

Desenvolvido por [Miguel Nunes](https://github.com/miguelns-silva) como projeto de estudo em Python, Banco de Dados e Programação Orientada a Objetos.
