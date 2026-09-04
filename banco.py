from rich import print 
from rich.panel import Panel 
import hashlib
import psycopg2
import os 
from dotenv import load_dotenv
import random
from datetime import date , datetime
from decimal import Decimal
import decimal
import time 

load_dotenv()

class Cliente:
    def __init__(self, nome, cpf, email, nascimento):
        self.nome = nome 
        self.cpf = cpf
        self.email = email
        self.nascimento = nascimento

    @staticmethod
    def validar_cpf(cpf):
        if len(cpf) != 11 or not cpf.isdigit():
            return False
        if len(set(cpf)) == 1:
            return False

        numeros = [int(numero) for numero in cpf]
        soma = 0

        for i in range(9):
            soma += numeros[i] * (10 - i)
 
        resto = soma % 11

        if resto < 2:
            primeiro_digito = 0
        else: primeiro_digito = 11 - resto

        if primeiro_digito != numeros[9]:
            return False

        soma = 0
        for i in range(10):
            soma += numeros[i] * (11 - i)
        resto = soma % 11
        if resto < 2:
            segundo_digito = 0
        else:
            segundo_digito = 11 - resto

        if segundo_digito != numeros[10]:
            return False
        
        return True

    def __str__(self):
        return f"Nome: {self.nome} | CPF: {self.cpf} | Email: {self.email} | Nascimento: {self.nascimento}"

    @property
    def cpf(self):
        return self.__cpf

    @cpf.setter
    def cpf(self, valor):
        if len(valor) != 11:
            raise ValueError("CPF deve ter dígitos!")
        if not valor.isdigit():
            raise ValueError("CPF deve conter apenas números!")
        if not Cliente.validar_cpf(valor):
            raise ValueError("CPF inválido!")
        self.__cpf = valor

class Conta:
    def __init__(self, id_cliente, numero_conta, saldo, senha, data_criacao):
        self.numero_conta = numero_conta
        self.saldo = saldo
        self.senha = senha
        self.data_criacao = data_criacao
        self.id_cliente = id_cliente

    @property
    def senha(self):
        return self.__senha_hash
    
    @senha.setter
    def senha(self, valor):
        self.__senha_hash = hashlib.sha256(valor.encode()).hexdigest()

    def validar_senha(self, senha):
        hash_digitada = hashlib.sha256(senha.encode()).hexdigest()
        return hash_digitada == self.__senha_hash

    @property
    def saldo(self):
        return self.__saldo 

    @saldo.setter
    def saldo(self, valor):
        if not isinstance(valor, Decimal):
            raise TypeError("O saldo da conta deve ser um número")
        if valor < 0:
            raise ValueError("O saldo da conta não pode ser negativo")
        self.__saldo = valor

class Transacoes:
    def __init__(self, id_conta, tipo, valor, data_transacao):
        self.id_conta = id_conta
        self.tipo = tipo
        self.valor = valor
        self.data_transacao = data_transacao

    @property
    def valor(self):
        return self.__valor

    @valor.setter
    def valor(self, valor):
        if not isinstance(valor, Decimal):
            raise TypeError("O valor da transação deve ser um número")
        if valor < 0:
            raise ValueError("O valor não pode ser negativo")
        self.__valor = valor 

class Bancodigital:
    def __init__(self):
        self.conexao = psycopg2.connect(
            host=os.getenv("DB_HOST"),
            database=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        )
        self.cursor = self.conexao.cursor()

    def cadastrar_cliente(self):
        nome = input("Digite seu nome completo: ").strip()
        if not nome:
            print("Nome não pode ficar vazio!")
            return
        cpf = input("Digite seu CPF (apenas números): ").strip()
        email = input("Digite seu email: ").strip()
        if not email or "@" not in email:
            print("Digite um email válido!")
            return
        while True:
            nascimento = input("Digite sua data de nascimento (AAAA-MM-DD) ou 0 para cancelar: ").strip()
            if nascimento == "0":
                print("Operação cancelada!")
                return
            try: 
                nascimento = datetime.strptime(nascimento, "%Y-%m-%d").date()
                break
            except ValueError:
                print("Data inválida! Digite no formato ANO-MÊS-DIA.")

        try: 
            cliente = Cliente(nome, cpf, email, nascimento)
        except ValueError as erro:
            print(f"Erro: {erro}")
            return
        
        try:
            self.cursor.execute(
                "insert into clientes (nome, cpf, email, data_nascimento) VALUES (%s, %s, %s, %s)",
                (cliente.nome, cliente.cpf, cliente.email, cliente.nascimento)
            )
            self.conexao.commit()
            print("Cliente cadastrado com sucesso. Seja muito bem vindo!")
        except psycopg2.errors.UniqueViolation as erro:
            self.conexao.rollback()
            if "cpf" in str(erro):
                print("Erro: já existe um cliente cadastrado com esse CPF!")
            elif "email" in str(erro):
                print("Erro: esse email já está em uso, escolha outro!")
            else:
                print("Erro: dado duplicado no cadastro")

    def criar_conta(self):
        while True:
            cpf = input("Digite o CPF do cliente (ou 0 para cancelar): ").strip()
            if cpf == "0":
                print("Operação cancelada.")
                return
            
            if len(cpf) != 11 or not cpf.isdigit():
                print("Digite os 11 números do seu CPF, apenas!")
                continue
            self.cursor.execute("select id from clientes where cpf = %s", (cpf,))
            cliente = self.cursor.fetchone()
            if not cliente:
                print("Cliente não encontrado!")
                continue
            id_cliente = cliente[0]
            break

        self.cursor.execute("select * from contas where id_cliente = %s", (id_cliente,))
        if self.cursor.fetchone():
            print("Esse cliente já possui uma conta!")
            return
        
        tentativas = 3
        senha = None
        sucesso = False

        while tentativas > 0:
            senha = input("Crie uma senha para a conta: ").strip()
            confirma_senha = input("Confirme a senha: ").strip()

            if not senha:
                tentativas -= 1
                print(f"A senha não pode ficar vazia! Tentativas restantes {tentativas}")
                continue

            if senha == confirma_senha:
                sucesso = True
                break

            tentativas -= 1
            print(f"As senhas não coincidem! Tentativas restantes: {tentativas}")

        if not sucesso:
            print("Número máximo de tentativas excedido. Operação cancelada.")
            return


        while True:
            numero_conta = str(random.randint(10000, 99999))
            self.cursor.execute("select * from contas where numero_conta = %s", (numero_conta,))
            if not self.cursor.fetchone():
                break

        try:
            c = Conta(id_cliente, numero_conta, Decimal(0), senha, date.today())
            self.cursor.execute(
                "insert into contas (id_cliente, numero_conta, saldo, senha_hash, data_criacao) values (%s, %s, %s, %s, %s)",
                (c.id_cliente, c.numero_conta, c.saldo, c.senha, c.data_criacao)
            )
            self.conexao.commit()
            print(f"Conta criada com sucesso! Número da conta: {numero_conta}")
        except psycopg2.errors.UniqueViolation:
            self.conexao.rollback()
            print("Erro ao criar conta, tente novamente.")

    def depositar(self, resultado):
            numero_conta = resultado[3]
            self.cursor.execute("select id from contas where numero_conta = %s", (numero_conta,))
            conta = self.cursor.fetchone()
            if not conta:
                print("Conta não encontrada!")
                return

            try:
                valor = Decimal(input("Valor que deseja depositar: R$"))
            except decimal.InvalidOperation:
                print("Valor inválido! Digite apenas números.")
                return
            if valor <= 0:
                print("Valor inválido! Digite apenas números positivos!")
                return

            self.cursor.execute("update contas set saldo = saldo + %s where numero_conta = %s", (valor, numero_conta,))
            self.cursor.execute(
                "insert into transacoes (id_conta, tipo, valor) values (%s, %s, %s)",
                (conta[0], "deposito", valor)
            )
            self.conexao.commit()
            print("Saldo atualizado com sucesso!")

    def sacar(self, resultado):
        numero_conta = resultado[3]
        self.cursor.execute("select id, saldo, senha_hash from contas where numero_conta = %s", (numero_conta,))
        conta = self.cursor.fetchone()
        if not conta:
            print("Conta não encontrada!")
            return

        tentativas = 3
        senha = None

        while tentativas > 0:
            senha = input("Para confirmar a operação, digite novamente sua senha: ")
            senha_hash = hashlib.sha256(senha.encode()).hexdigest()
            if senha_hash == conta[2]:
                break
            else:
                tentativas -= 1
                print(f"As senhas não coincidem! Tentativas restantes: {tentativas}")

        if senha_hash != conta[2]:
            print("Número máximo de tentativas excedido. Operação cancelada.")
            return

        try:
            valor_saque = Decimal(input("Valor que deseja sacar: R$"))
        except decimal.InvalidOperation:
            print("Valor inválido! Digite apenas números.")
            return
        if valor_saque <= 0 or valor_saque > conta[1]:
            print("Saque negado! O valor deve ser um número positivo e menor que o saldo atual que há em sua conta!")
            return

        self.cursor.execute("update contas set saldo = saldo - %s where numero_conta = %s", (valor_saque, numero_conta,))
        self.cursor.execute(
            "insert into transacoes (id_conta, tipo, valor) values (%s, %s, %s)",
            (conta[0], "saque", valor_saque)
        )
        self.conexao.commit()
        print("Saldo atualizado com sucesso!")

    def consultar_extrato(self, resultado):
        id_conta = resultado[2]
        
        self.cursor.execute("select * from transacoes where id_conta = %s", (id_conta,))
        extrato = self.cursor.fetchall()
        for e in extrato:
            print(f"Tipo: {e[2]} | Valor: R${e[3]:.2f} | Data: {e[4]}")      

    def consultar_saldo(self, resultado):
        numero_conta = resultado[3]
        self.cursor.execute("select saldo from contas where numero_conta = %s", (numero_conta,))
        conta = self.cursor.fetchone()
        if not conta:
            print("Conta não encontrada")
            return

        print(f"Saldo da conta {numero_conta}: R${conta[0]:.2f}")

    def transferir(self, resultado):
        conta_origem = resultado[3]
        self.cursor.execute("select * from contas where numero_conta = %s", (conta_origem,))
        conta = self.cursor.fetchone()
        if not conta:
            print("Conta não encontrada!")
            return

        tentativas = 3
        senha = None
        
        while tentativas > 0:
            senha = input("Para confirmar a operação, digite novamente sua senha: ")
            senha_hash = hashlib.sha256(senha.encode()).hexdigest()
            if senha_hash == conta[4]:
                break
            else:
                tentativas -= 1
                print(f"As senhas não coincidem! Tentativas restantes: {tentativas}")
        
        if senha_hash != conta[4]:
            print("Número máximo de tentativas excedido. Operação cancelada.")
            return

        conta_destino = input("Número da conta que deseja transferir: ")
        self.cursor.execute("""select clientes.nome, contas.id, contas.saldo
                            from contas
                            join clientes on contas.id_cliente = clientes.id
                            where contas.numero_conta = %s""", (conta_destino,))
        destino = self.cursor.fetchone()
        if not destino:
            print("Conta destino não encontrada!")
            return

        if conta_origem == conta_destino:
            print("Não é possível transferir para a própria conta!")
            return

        resp = input(f"Deseja fazer uma transferência para {destino[0]}? [S/N]").upper().strip()
        if not resp or resp[0] == "N":
            print("Operação cancelada!")
            return

        if resp[0] != "S":
            print("Opção inválida! Digite S ou N.")
            return

    
        try:
            valor = Decimal(input("Valor que deseja transferir: R$"))
        except decimal.InvalidOperation:
            print("Valor inválido! Digite apenas números.")
            return
        if valor <= 0:
            print("Valor inválido! Digite apenas números positivos!")
            return
        if valor > conta[3]:
            print("Saldo insuficiente!")
            return
        try:
            self.cursor.execute("update contas set saldo = saldo + %s where numero_conta = %s", (valor, conta_destino))
            self.cursor.execute("update contas set saldo = saldo - %s where numero_conta = %s", (valor, conta_origem))
            self.cursor.execute("insert into transacoes (id_conta, tipo, valor) values (%s, %s, %s)",
                                (conta[0], "transferencia_enviada", valor))
            self.cursor.execute("insert into transacoes (id_conta, tipo, valor) values (%s, %s, %s)",
                                (destino[1], "transferencia_recebida", valor))
            self.conexao.commit()
            print("Transferência realizada com sucesso!")
        except Exception:
            self.conexao.rollback()
            print("Erro na transferência. Operação cancelada!")


    def login(self):
        cpf = input("Informe seu CPF: ")
        if len(cpf) != 11 or not cpf.isdigit():
            print("Digite os 11 números do seu CPF, apenas!")
            return
        self.cursor.execute("""select clientes.nome, clientes.id, contas.id, contas.numero_conta, contas.senha_hash
        from clientes
        join contas on clientes.id = contas.id_cliente
        where clientes.cpf = %s""" , (cpf,))
        resultado = self.cursor.fetchone()
        if not resultado:
            print("Conta não encontrada!")
            return

        tentativas = 3
        senha = None
                
        while tentativas > 0:
            senha = input("Digite a senha da sua conta: ")
            senha_hash = hashlib.sha256(senha.encode()).hexdigest()
            if senha_hash == resultado[4]:
                break
            else:
                tentativas -= 1
                print(f"Senha incorreta! Tentativas restantes: {tentativas}")
                
        if senha_hash != resultado[4]:
            print("Número máximo de tentativas excedido. Operação cancelada.")
            return

        self.menu(resultado)
    
    def tela_inicial(self):
        while True:
            conteudo = ''
            conteudo += """1. Cadastrar cliente
2. Criar conta
3. Entrar
4. Sair"""

            panel = Panel(conteudo, title="Casa da Moeda Real")
            print(panel)

            try:
                esc = int(input("Qual opção você deseja? "))
            except ValueError:
                print("Digite um número válido!")
                continue

            match esc:
                case 1:
                    self.cadastrar_cliente()
                case 2:
                    self.criar_conta()
                case 3:
                    self.login()
                case 4:
                    self.cursor.close()
                    self.conexao.close()
                    print("Obrigado por usar a Casa da Moeda Real! Até logo!")
                    break
                case _:
                    print("Opção inválida!")
                    continue


    def menu(self, resultado):
        while True:
            conteudo = ''
            conteudo += f"""Bem vindo, {resultado[0]}
Conta: {resultado[3]}

1. Consultar saldo
2. Consultar extrato
3. Depositar
4. Sacar
5. Transferir
6. Sair da conta"""
            panel = Panel(conteudo, title="Casa da Moeda Real")
            print(panel)

            try:
                esc = int(input("Qual opção você deseja? "))
            except ValueError:
                print("Digite um número válido!")
                continue

            match esc:
                case 1:
                    self.consultar_saldo(resultado)
                case 2:
                    self.consultar_extrato(resultado)
                case 3:
                    self.depositar(resultado)
                case 4:
                    self.sacar(resultado)
                case 5:
                    self.transferir(resultado)
                case 6:
                    print("Saindo da conta...")
                    time.sleep(2)
                    break
                case _:
                    print("Opção inválida!")
                    continue

if __name__ == "__main__":
    banco = Bancodigital()
    banco.tela_inicial()