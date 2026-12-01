# ==============================================================================
# PROJETO: MyGames
# MÓDULO: engine.py
# DATA DE CRIAÇÃO: 28/05/2026
# TÍTULO: Motor de Regras e Integração de Banco de Dados
# FUNÇÃO: Módulo core do sistema responsável por toda a camada de persistência 
# de dados (MySQL), cálculos de perícia (depreciação de valores), integração com 
# APIs externas (IBGE) e envio de comunicações automatizadas (e-mail). Orquestra 
# a lógica entre o front-end e o banco de dados.
#
# HISTÓRICO DE ALTERAÇÕES:
# - 28/05/2026: Inclusão do cabeçalho padrão de documentação.
# - 29/05/2026: Implementação do multiplicador de preço por região de atendimento.
# - 29/05/2026: Exibição do bônus/ajuste regional no corpo do e-mail de resumo.
# - 29/05/2026: Inclusão da política de avaliação física presencial no corpo do e-mail.
# - 30/05/2026: Correção na função salvar_lead com lógica de UPSERT baseada em CPF para evitar duplicação de cadastros.
# - 02/06/2026: Remoção da exibição visual do bônus regional e preços riscados no corpo do e-mail.
# - 02/06/2026: Adição da função salvar_feedback_recusa para o fluxo V2.9.
# - 02/06/2026: Inclusão do valor total do lote no início do corpo do e-mail (enviar_email_resumo).
# - 04/06/2026: Inclusão do parâmetro quantidade na função calcular_cotacao_final para multiplicação correta de múltiplos itens.
# - 09/06/2026: Implementação da função de integração com API dos Correios (Logística Reversa) para validação via log.
# - 10/06/2026: Inclusão do interceptador Mock 'fake' e integração automática da logística reversa na criação do protocolo.
# - 10/06/2026: Hotfix na função calcular_cotacao_final para corrigir digitação no nome da coluna (fator_depreciacao).
# - 10/06/2026: Formatação e inserção dos dados de postagem (e-ticket e rastreio) no corpo do e-mail de resumo.
# - 11/06/2026: Inclusão de status_id = 1 na função finalizar_proposta.
# - 13/06/2026: Migração da integração dos Correios para arquitetura SOAP/XML. Inclusão de roteamento dinâmico de serviço (PAC/SEDEX) por faixa de CEP.
# - 15/06/2026: Inclusão da função obter_dados_empresa para corrigir o AttributeError na geração do protocolo mobile.
# - 16/06/2026: Dinamização dos dados do remetente (e-mail e nome fantasia) no envio de e-mails, buscando da tabela dados_empresa com LIMIT 1.
# - 16/06/2026: Inclusão de formataddr para mascarar o remetente oficial do GMail com o Nome Fantasia da empresa na caixa de entrada do cliente.
# - 16/06/2026: Correção de autenticação WS-Security na integração SOAP dos Correios e roteamento dinâmico de URL de homologação/produção.
# - 16/06/2026: Ajuste na URL de homologação da integração Correios (adição do sufixo ?wsdl) para resolver erro HTTP 404.
# - 19/06/2026: Refatoração da função gerar_logistica_reversa para integração com o Portal Postal via SOAP (PrePostagemXml) e ajuste na chamada em finalizar_proposta.
# - 20/06/2026: Remoção da exibição do E-Ticket no corpo do e-mail de resumo e atualização das instruções de postagem.
# - 23/06/2026: Implementação da dupla barreira de validação em calcular_cotacao_final (Backend Business Rules).
# - 23/06/2026: Adição do xml.sax.saxutils (escape) para sanitização rigorosa de caracteres especiais na integração dos Correios.
# - 26/06/2026: Validação da dinamização do nome fantasia no e-mail (enviar_email_resumo) e remoção de strings "MyGames" hardcoded na integração dos Correios.
# - 26/06/2026: Refatoração da função enviar_email_resumo para formato HTML rico, aplicando o template de cópia do PDF (com negritos e caixa alta) e listagem dinâmica de produtos.
# - 02/07/2026: Correção na função registrar_item_periciado substituindo a coluna inexistente 'quantidade' por 'qtd_declarada' no INSERT do banco de dados.
# - 04/07/2026: Atualização da dupla barreira em calcular_cotacao_final para permitir consoles desbloqueados específicos (PS1, PS2 e PS Vita).
# - 04/07/2026: Integração do campo valor_cred_base nas funções calcular_cotacao_final e buscar_produtos_por_categoria.
# - 05/07/2026: Correção na função enviar_email_resumo para multiplicar o valor unitário pela quantidade do item na listagem do e-mail.
# - 07/07/2026: Refatoração na função calcular_cotacao_final para remover a multiplicação por quantidade, garantindo o retorno estrito do valor unitário.
# - 09/07/2026: Refatoração na função enviar_email_resumo para remover credenciais SMTP hardcoded e parametrizar consumo seguro via variáveis de ambiente (.env).
# - 27/07/2026: Substituição da terminologia 'Logística Reversa' por 'Código de Rastreio', e formatação/exibição do CEP de destino no e-mail.
# - 27/07/2026: Implementação da Solução "Modo 1" (Workaround Portal Postal): Remoção da tag <reversa>1</reversa>. Empresa alocada na raiz (Destinatário) para viabilizar chave de busca por CEP no balcão, resultando em etiqueta espelhada. Cliente alocado no bloco <remetente>.
# - 28/07/2026: AJUSTE FINAL: Adição da tag <cartao_postagem>, <peso> e <dimensoes> para garantir faturamento no contrato e não reprovação do Portal Postal. Mantido Modo Espelhado.
# - 23/10/2026: Remoção da função consultar_municipios_ibge() e rotinas de cache, pois a busca foi descentralizada para o front-end, aliviando o servidor.
# - 23/10/2026: Implementação da função enviar_webhook_novo_protocolo para integração com o Agente de WhatsApp (Fluxo A), consumindo parâmetros dinâmicos do .env.
# - 24/10/2026: Refatoração da função gerar_codigo_rastreio para consumir a API REST/JSON dos Correios (Pré-postagem V1). Inclusão do mecanismo de autenticação OAuth2 (obter_token_correios) e remoção das bibliotecas XML.
# - 24/10/2026: Correção de validações PPN da API REST dos Correios: injeção de CPF/CNPJ obrigatórios, ajuste de logisticaReversa para 'N', formatação do cienteObjetoNaoProibido como numérico e formato de caixa (2).
# - 29/10/2026: Integração dinâmica do webhook (Gatilho A) na finalização da proposta utilizando processamento assíncrono (Thread).
# - 29/10/2026: Adição de sobreposição (override) de telefone (5532998522450) no enviar_webhook_novo_protocolo exclusivo para ambiente de homologação.
# - 04/11/2026: Atualização da função finalizar_proposta e enviar_webhook_novo_protocolo para inclusão de data_promessa e data_expiracao no payload do Gatilho A (N8N).
# - 04/11/2026: Padronização total do e-mail com tabelas HTML para alinhamento absoluto dos dois pontos e formatação de negritos nos dados de postagem e itens.
# - 06/11/2026: Migração da integração dos Correios de SOAP para REST API V1 com Logística Reversa parametrizada e injeção de e-mail (PPN-252) e cálculo dinâmico do prazoValidadePrePostagem com base no .env.
# - 06/11/2026: Remoção das instruções ao atendente no e-mail de resumo de desenvolvimento.
# - 06/11/2026: Refatoração visual do e-mail do cliente, removendo o CEP de Destino e ajustando o texto de instruções de postagem (Logística Reversa).
# - 09/11/2026: Criação da função cancelar_protocolo_por_webhook para integração do Gatilho C2 (Cancelamento via WhatsApp).
# - 09/11/2026: Ajuste na função cancelar_protocolo_por_webhook para apontar o status_id = 17 (Cancelado pelo cliente).
# - 09/11/2026 (TESTE GATILHO C1): Data de expiração fixa ("08/11/2026") injetada temporariamente no webhook (Gatilho A) para validar regra do N8N.
# - 10/11/2026: Limpeza de código removendo mocks de testes de duplicidade e expiração fixa no webhook (Gatilho A).
# - 11/11/2026: Implementação de política de retentativas (backoff 1m, 5m, 15m, 60m) na função enviar_webhook_novo_protocolo conforme contrato N8N de produção.
# - 13/11/2026: Padronização e sanitização da leitura de variáveis .env (N8N_WEBHOOK_URL, N8N_BEARER_TOKEN, AMBIENTE_EXECUCAO, PILOTO_TELEFONE_OVERRIDE) em enviar_webhook_novo_protocolo e registro de motivo no cancelamento via webhook C2.
# - 16/11/2026: Atualização da função cancelar_protocolo_por_webhook para gravar status = 'Cancelado' (novo valor do ENUM) juntamente com status_id = 17 e validar estados terminais ('Finalizado', 'Cancelado', 'Expirado', 'Recusado').
# - 21/11/2026: Implementação das funções reagendar_protocolo_por_webhook (status_id = 20) e registrar_falta_contato_por_webhook (status_id = 21) para o fluxo de repescagem pós-expiração com o N8N.
# - 23/11/2026: Correção do usuario_admin_id (de NULL para 1) nos inserts de historico_status_protocolo das funções de repescagem.
# - 24/11/2026: Realinhamento dos IDs de status para compatibilidade com a base de produção (Cancelado pelo cliente=21, Reagendado=24, Carência=25; elegibilidade de repescagem=1, 23, 24, 25).
# - 27/11/2026: Substituição do usuario_admin_id fixo (1) por subconsulta dinâmica do primeiro administrador válido nos inserts de historico_status_protocolo das funções de repescagem.
# - 28/11/2026: Direcionamento do usuario_admin_id para o usuário de serviço dedicado webhooks_n8n (com fallback seguro) nas funções de webhook C2 e repescagem, incluindo registro de histórico no cancelamento C2.
# - 01/12/2026: Bloqueio de gravação de protocolo e disparo do Gatilho A em finalizar_proposta quando a API dos Correios falhar (sem codigo_rastreio/e_ticket), e adição de 1 retentativa rápida em gerar_codigo_rastreio.
# - 01/12/2026: Normalização automática do DDI 55 no telefone enviado pelo webhook Gatilho A (enviar_webhook_novo_protocolo) para atender validação da API N8N.
# ==============================================================================

import mysql.connector
from mysql.connector import Error
from decimal import Decimal
import datetime
from zoneinfo import ZoneInfo
import time
import smtplib
import json
import re
import requests
import base64
import logging
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr 
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - [CORREIOS] %(levelname)s - %(message)s')

TOKEN_CACHE = {"token": None, "expira_em": None}

def _limpar_env(chave, padrao=''):
    valor = os.getenv(chave)
    if valor is None:
        return padrao
    return str(valor).strip().strip('"').strip("'").strip()

def obter_token_correios():
    global TOKEN_CACHE
    
    cliente_id = os.getenv('CORREIOS_CLIENT_ID', '').strip()
    cliente_secret = os.getenv('CORREIOS_CLIENT_SECRET', '').strip()
    cartao_postagem = os.getenv('CORREIOS_CARTAO_POSTAGEM', '').strip()
    
    if not cliente_id or not cliente_secret:
        logging.error("Credenciais CORREIOS_CLIENT_ID ou CORREIOS_CLIENT_SECRET ausentes no .env")
        return None

    if TOKEN_CACHE["token"] and TOKEN_CACHE["expira_em"] and TOKEN_CACHE["expira_em"] > datetime.datetime.now() + datetime.timedelta(minutes=5):
        return TOKEN_CACHE["token"]

    url_token = "https://api.correios.com.br/token/v1/autentica/cartaopostagem"
    auth_str = f"{cliente_id}:{cliente_secret}"
    auth_base64 = base64.b64encode(auth_str.encode("utf-8")).decode("utf-8")
    
    headers = {
        "Authorization": f"Basic {auth_base64}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    payload = {"numero": cartao_postagem}
    
    try:
        resp = requests.post(url_token, json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        token = data.get("token") or data.get("access_token")
        TOKEN_CACHE["token"] = token
        TOKEN_CACHE["expira_em"] = datetime.datetime.now() + datetime.timedelta(seconds=data.get("expires_in", 28800))
        return token
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro na API de autenticação Correios: {e}")
        return None

def conectar_bd():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS"),
            database=os.getenv("DB_NAME")
        )
        return connection
    except Error as e:
        print(f"ERRO CRÍTICO: Falha na conexão com o MySQL: {e}")
        return None

def salvar_lead(dados):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        whatsapp = ''.join(filter(str.isdigit, str(dados['whatsapp'])))
        cpf = ''.join(filter(str.isdigit, str(dados.get('cpf', '')))) if dados.get('cpf') else None
        cep = ''.join(filter(str.isdigit, str(dados.get('cep', '')))) if dados.get('cep') else None

        cliente_existente_id = None

        if cpf:
            cursor.execute("SELECT id FROM clientes_usuarios WHERE cpf = %s LIMIT 1", (cpf,))
            res = cursor.fetchone()
            if res:
                cliente_existente_id = res['id']

        if cliente_existente_id:
            sql_update = """UPDATE clientes_usuarios SET 
                            nome_completo = %s, email = %s, whatsapp = %s, 
                            cidade = %s, estado_nome = %s, estado_uf = %s, 
                            origem_lead = %s, cep = COALESCE(%s, cep)
                            WHERE id = %s"""
            cursor.execute(sql_update, (
                dados['nome_completo'], dados['email'], whatsapp, 
                dados['cidade'], dados.get('estado_nome'), dados.get('estado_uf'), 
                dados['origem_lead'], cep, cliente_existente_id
            ))
            db.commit()
            return cliente_existente_id
        else:
            sql_insert = """INSERT INTO clientes_usuarios 
                     (nome_completo, email, whatsapp, cidade, estado_nome, estado_uf, origem_lead, cpf, cep) 
                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(sql_insert, (
                dados['nome_completo'], dados['email'], whatsapp, 
                dados['cidade'], dados.get('estado_nome'), dados.get('estado_uf'), 
                dados['origem_lead'], cpf, cep
            ))
            db.commit()
            return cursor.lastrowid

    except Error as e:
        print(f"ERRO: Falha ao persistir lead: {e}")
        return None
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_cliente(cliente_id):
    db = conectar_bd()
    if not db: return {}
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT * FROM clientes_usuarios WHERE id = %s", (cliente_id,))
        return cursor.fetchone() or {}
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_cliente_por_cpf(cpf_num):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT * FROM clientes_usuarios WHERE cpf = %s", (cpf_num,))
        return cursor.fetchone()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def atualizar_cadastro_completo(cliente_id, dados):
    db = conectar_bd()
    if not db: return False
    try:
        cursor = db.cursor()
        cpf = ''.join(filter(str.isdigit, str(dados.get('cpf', ''))))
        cep = ''.join(filter(str.isdigit, str(dados.get('cep', ''))))
        whatsapp = ''.join(filter(str.isdigit, str(dados.get('whatsapp', ''))))
        sql = "UPDATE clientes_usuarios SET cpf = %s, cep = %s, whatsapp = %s, endereco = %s, numero = %s, complemento = %s, bairro = %s, chave_pix = %s WHERE id = %s"
        cursor.execute(sql, (cpf, cep, whatsapp, dados.get('endereco'), dados.get('numero'), dados.get('complemento'), dados.get('bairro'), dados.get('chave_pix'), cliente_id))
        db.commit()
        return True
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_produto_por_id(produto_id):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT * FROM catalogo_mestre WHERE id = %s", (produto_id,))
        return cursor.fetchone()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def calcular_cotacao_final(produto_id, estado_id, multiplicador_regiao=1.00, quantidade=1, pergunta_extra=""):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        produto = obter_produto_por_id(produto_id)
        if not produto: return None
        
        cursor.execute("SELECT descricao, fator_depreciacao FROM opcoes_estado WHERE id = %s", (estado_id,))
        estado = cursor.fetchone()
        
        categoria_id_str = str(produto.get('categoria_id'))
        texto_estado = estado['descricao'].lower() if estado and estado.get('descricao') else ""
        texto_extra = str(pergunta_extra).lower()
        
        if categoria_id_str == '1':
            if 'não funciona' in texto_estado:
                raise ValueError("Item recusado pela regra de negócio: Console não funciona.")
            if 'desbloqueado' in texto_extra:
                nome_lower = produto.get('nome_produto', '').lower()
                excecoes = ['ps1', 'playstation 1', 'ps2', 'playstation 2', 'vita']
                if not any(exc in nome_lower for exc in excecoes):
                    raise ValueError("Item recusado pela regra de negócio: Este modelo de console não é aceito desbloqueado.")
        elif categoria_id_str == '2':
            if 'pirata' in texto_extra:
                raise ValueError("Item recusado pela regra de negócio: Controle não original.")
        elif categoria_id_str == '4':
            if 'não funciona' in texto_estado:
                raise ValueError("Item recusado pela regra de negócio: Jogo não funciona.")
        elif categoria_id_str == '3':
            if 'pirata' in texto_extra:
                raise ValueError("Item recusado pela regra de negócio: Acessório não original.")
        
        fator_raw = estado['fator_depreciacao'] if estado and estado.get('fator_depreciacao') is not None else 1.0
        fator = Decimal(str(fator_raw).replace(',', '.'))
        multiplicador = Decimal(str(multiplicador_regiao))
        
        base_pix_raw = produto['valor_pix_base'] if produto.get('valor_pix_base') is not None else 0.0
        base_cred_raw = produto['valor_cred_base'] if produto.get('valor_cred_base') is not None else 0.0
        
        valor_unitario_pix = Decimal(str(base_pix_raw).replace(',', '.')) * fator * multiplicador
        valor_unitario_cred = Decimal(str(base_cred_raw).replace(',', '.')) * fator * multiplicador
        
        return {
            "produto": produto['nome_produto'], 
            "valor_final": float(valor_unitario_pix),
            "valor_final_pix": float(valor_unitario_pix),
            "valor_final_cred": float(valor_unitario_cred),
            "multiplicador_aplicado": float(multiplicador_regiao),
            "quantidade_considerada": int(quantidade)
        }
    
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def registrar_item_periciado(protocolo_id, item):
    db = conectar_bd()
    if not db: return False
    try:
        cursor = db.cursor(dictionary=True)
        sql = "INSERT INTO itens_periciados (protocolo_id, produto_id, qtd_declarada, fotos_json, comentarios, valor_pix_unitario, valor_cred_unitario) VALUES (%s, %s, %s, %s, %s, %s, %s)"
        cursor.execute(sql, (
            protocolo_id, 
            item['produto_id'], 
            item.get('quantidade', 1), 
            item.get('fotos_json'), 
            item.get('comentarios', ''), 
            item['valor_pix_unitario'], 
            item['valor_cred_unitario']
        ))
        db.commit()
        return True
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_dados_empresa():
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM dados_empresa LIMIT 1")
        resultado = cursor.fetchone()
        if not resultado:
            print("AVISO: A tabela 'dados_empresa' está vazia no banco de dados!")
        return resultado
    except Exception as e:
        print(f"Erro ao buscar dados da empresa: {e}")
        return None
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def enviar_email_resumo(cliente, dados_email, itens_avaliados):
    try:
        empresa = obter_dados_empresa()
        nome_fantasia = empresa.get('nome_fantasia', 'Loja') if empresa else 'Loja'
        cartao_postagem = os.getenv('CORREIOS_CARTAO_POSTAGEM', '')
        
        cep_bruto = ''.join(filter(str.isdigit, str(empresa.get('cep', '')))) if empresa else ''
        cep_empresa_formatado = f"{cep_bruto[:5]}-{cep_bruto[5:]}" if len(cep_bruto) == 8 else cep_bruto

        remetente_login = os.getenv('EMAIL_USER')
        senha = os.getenv('EMAIL_PASS')
        host_smtp = os.getenv('EMAIL_HOST')
        porta_smtp = int(os.getenv('EMAIL_PORT', 587))
        
        msg = MIMEMultipart('alternative')
        msg['From'] = formataddr((nome_fantasia, remetente_login))
        msg['To'] = cliente['email']
        msg['Subject'] = f"Confirmação {nome_fantasia} - Protocolo {dados_email['protocolo']}"

        # --- ITENS INCLUÍDOS ALINHADOS POR TABELA ---
        html_itens_linhas = ""
        tem_analise_manual = False
        
        for item in itens_avaliados:
            quantidade = int(item.get('quantidade', 1))
            nome_prod = f"{item.get('produto_nome')} (Qtd: {quantidade})"
            
            if item.get('is_outros'):
                valor_str = "Sob Consulta"
                tem_analise_manual = True
            else:
                valor_final = float(item['valor_pix_unitario']) * quantidade
                valor_str = f"R$ {valor_final:.2f}"
                
            html_itens_linhas += f"""
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Produto</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;">{nome_prod}</td>
                </tr>
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Valor</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;">{valor_str}</td>
                </tr>
                <tr><td colspan="3" style="padding: 5px 0;"></td></tr>
            """

        html_itens = f"""
        <p><strong>ÍTENS INCLUÍDOS NA VENDA:</strong></p>
        <table style="font-family: Arial, sans-serif; font-size: 14px; color: #333; border-collapse: collapse; margin-bottom: 15px;">
            {html_itens_linhas}
        </table>
        """

        aviso_manual_html = ""
        if tem_analise_manual:
            aviso_manual_html = """
            <br>
            <p><strong>AVISO SOBRE ITENS SOB CONSULTA:</strong></p>
            <p>Notamos que o seu lote contém itens que não estão cadastrados em nosso sistema padrão. 
            Nossa equipe técnica avaliará as informações e fotos enviadas, e entrará em contato 
            com você em até 24 hours úteis para apresentar a oferta final destes itens.</p>
            <br>
            """

        html_logistica = ""
        if dados_email.get('codigo_rastreio'):
            data_promessa_str = dados_email.get('data_promessa', '')
            data_expiracao_str = dados_email.get('data_expiracao', '')
            
            alerta_atencao_html = f"""
            <div style="background-color: #fff3f3; border-left: 4px solid #d32f2f; padding: 12px; margin: 15px 0;">
                <p style="color: #d32f2f; margin: 0 0 8px 0; font-weight: bold;">ATENÇÃO!</p>
                <p style="color: #333; margin: 0 0 6px 0;">Conforme agendamento, a sua postagem está prevista para o dia <strong>{data_promessa_str}</strong>.</p>
                <p style="color: #333; margin: 0 0 6px 0;">Para garantir o valor desta oferta, a postagem deve ser realizada nos Correios no máximo até o dia <strong>{data_expiracao_str}</strong>.</p>
                <p style="color: #333; margin: 0; font-weight: bold;">Você não deve realizar nenhum pagamento. O custo do envio é por nossa conta!</p>
            </div>
            """
            
            # --- DADOS DE POSTAGEM ALINHADOS POR TABELA E NEGRITOS AJUSTADOS ---
            html_logistica = f"""
            {alerta_atencao_html}
            <p><strong>DADOS DE POSTAGEM:</strong></p>
            <table style="font-family: Arial, sans-serif; font-size: 14px; color: #333; border-collapse: collapse; margin-bottom: 15px;">
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Código de Postagem</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;"><strong>{dados_email['codigo_rastreio']}</strong></td>
                </tr>
            </table>
            <p>O próximo passo é você embalar todos os itens numa caixa e se dirigir a unidade dos CORREIOS mais próxima com o código de postagem: <strong>{dados_email['codigo_rastreio']}</strong>.</p>
            """

        # --- CABEÇALHO COM TABELA PARA ALINHAMENTO PERFEITO DOS DOIS PONTOS ---
        corpo_html = f"""
        <div style="font-family: Arial, sans-serif; font-size: 14px; color: #333; line-height: 1.5;">
            <p>Olá {cliente['nome_completo']},</p>
            <p>Muito obrigado por realizar a venda de seu Game Usado para a <strong>{nome_fantasia}</strong>!</p>
            <p>Segue seu protocolo abaixo para acompanhamento do processo:</p>
            
            <table style="font-family: Arial, sans-serif; font-size: 14px; color: #333; border-collapse: collapse; margin-bottom: 15px;">
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Protocolo</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;"><strong>{dados_email['protocolo']}</strong></td>
                </tr>
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Valor Total do Lote (PIX)</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;"><strong>R$ {dados_email.get('total_pix', 0.0):.2f}</strong></td>
                </tr>
            </table>
            
            {html_logistica}
            
            {html_itens}
            
            {aviso_manual_html}
            
            <p>Assim que recebermos os itens, os mesmos passarão pela nossa <strong>PERÍCIA TÉCNICA</strong> e vamos te enviar o <strong>LAUDO</strong> e realizar o <strong>PAGAMENTO</strong> em até 48 hours úteis após o envio deste laudo.</p>
            <p>Caso haja qualquer divergência nas informações ou falha encontrada na perícia, nossa equipe entrará em contato com você!</p>
            
            <p><strong>POLÍTICA DE AVALIAÇÃO FÍSICA:</strong><br>
            Lembramos que as cotações acima são pré-avaliações baseadas nas informações fornecidas e considerando os produtos em perfeito estado de funcionamento sem itens faltantes.<br><br>
            A aprovação da oferta e o pagamento final estão sujeitos à conferência e avaliação técnica presencial pela nossa equipe, assim que os produtos forem recebidos em nossa empresa via Correios.</p>
            
            <p>A <strong>{nome_fantasia}</strong> atua a mais de 34 anos no mercado tendo atendido dezenas de milhares de clientes satisfeitos.</p>
            <p>É grande prazer tê-lo como nosso cliente.</p>
            
            <br>
            <p>Atenciosamente,<br>Equipe <strong>{nome_fantasia}</strong></p>
        </div>
        """
            
        msg.attach(MIMEText(corpo_html, 'html', 'utf-8'))
        
        server = smtplib.SMTP(host_smtp, porta_smtp)
        server.starttls()
        server.login(remetente_login, senha)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e: 
        import traceback
        logging.error(f"FALHA CRÍTICA NO SMTP: {str(e)}")
        logging.error(traceback.format_exc())
        return False

def finalizar_proposta(dados_proposta):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor()
        agora = datetime.datetime.now()
        protocolo = f"MG-{agora.year}-{dados_proposta['cliente_id']}-{agora.strftime('%H%M%S')}"
        
        canal_id = dados_proposta.get('canal_aquisicao_id')
        cliente = obter_cliente(dados_proposta['cliente_id'])
        
        dados_remetente = {
            "nome": cliente.get('nome_completo', ''),
            "email": cliente.get('email', ''), 
            "cep": cliente.get('cep', ''),
            "logradouro": cliente.get('endereco', ''),
            "numero": cliente.get('numero', ''),
            "complemento": cliente.get('complemento', ''),
            "bairro": cliente.get('bairro', ''),
            "cidade": cliente.get('cidade', ''),
            "uf": cliente.get('estado_uf', ''),
            "ddd": "11",  
            "telefone": cliente.get('whatsapp', ''),
            "cpf": cliente.get('cpf', '') 
        }
        
        itens_avaliados = dados_proposta.get('itens', [])
        if not itens_avaliados:
            itens_avaliados = [{'produto_nome': 'Produtos Diversos', 'quantidade': 1, 'valor_pix_unitario': 0.00}]
            
        e_ticket, codigo_rastreio = gerar_codigo_rastreio(dados_remetente, protocolo, itens_avaliados)
        
        # Trava de integridade: não grava protocolo sem etiqueta válida dos Correios
        if not codigo_rastreio or not e_ticket:
            logging.error(f"Protocolo {protocolo} abortado antes da gravação: API dos Correios não retornou código de rastreio.")
            return {
                "erro_correios": True,
                "e_ticket": None,
                "codigo_rastreio": None
            }

        sql = """INSERT INTO protocolos_recompra 
                  (cliente_id, numero_protocolo, status, status_id, valor_total_pix, valor_total_credito, data_criacao, canal_aquisicao_id, e_ticket, codigo_rastreio) 
                  VALUES (%s, %s, 'Aberto', 1, %s, %s, NOW(), %s, %s, %s)"""
        
        cursor.execute(sql, (
            dados_proposta['cliente_id'], 
            protocolo, 
            dados_proposta['total_pix'], 
            dados_proposta['total_cred'], 
            canal_id,
            e_ticket,
            codigo_rastreio
        ))
        
        p_id = cursor.lastrowid
        db.commit()
        
        try:
            threading.Thread(
                target=enviar_webhook_novo_protocolo,
                args=(
                    protocolo, 
                    cliente, 
                    itens_avaliados, 
                    dados_proposta['total_pix'], 
                    codigo_rastreio,
                    dados_proposta.get('data_promessa'),
                    dados_proposta.get('data_expiracao')
                )
            ).start()
        except Exception as e:
            logging.error(f"Falha ao iniciar thread do webhook N8N: {e}")

        return {
            "id": p_id, 
            "numero": protocolo,
            "e_ticket": e_ticket,
            "codigo_rastreio": codigo_rastreio
        }
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def salvar_feedback_recusa(dados):
    db = conectar_bd()
    if not db: return False
    try:
        cursor = db.cursor()
        sql = """INSERT INTO feedbacks_recusa 
                  (sessao_uuid, motivo_texto, cidade_informada, estado_uf, canal_aquisicao, 
                   valor_oferta_recusada, itens_carrinho_json, user_agent, ip_origem, data_recusa) 
                  VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())"""
        
        valores = (
            dados.get('sessao_uuid'),
            dados.get('motivo_texto'),
            dados.get('cidade_informada'),
            dados.get('estado_uf'),
            dados.get('canal_aquisicao'),
            dados.get('valor_oferta_recusada', 0.0),
            dados.get('itens_carrinho_json'),
            dados.get('user_agent'),
            dados.get('ip_origem')
        )
        
        cursor.execute(sql, valores)
        db.commit()
        return True
    except Error as e:
        print(f"ERRO: Falha ao salvar feedback de recusa: {e}")
        return False
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_multiplicador_regiao(cidade, estado_uf):
    db = conectar_bd()
    if not db: return 1.00
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        query = "SELECT multiplicador_preco FROM regioes_atendimento WHERE cidade = %s AND estado_uf = %s AND ativo = 1"
        cursor.execute(query, (cidade, estado_uf))
        res = cursor.fetchone()
        
        if res and res.get('multiplicador_preco') is not None:
            return float(res['multiplicador_preco'])
            
        return 1.00
    except Error as e:
        print(f"ERRO: Falha ao buscar multiplicador de região: {e}")
        return 1.00
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def buscar_produtos_por_categoria(categoria_id):
    db = conectar_bd()
    if not db: return []
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT id, nome_produto, plataforma, foto_oficial_url, valor_pix_base, valor_cred_base FROM catalogo_mestre WHERE categoria_id = %s AND ativo = 1 ORDER BY nome_produto", (categoria_id,))
        return cursor.fetchall()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def buscar_opcoes_pericia(categoria_id):
    db = conectar_bd()
    if not db: return []
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT id, descricao FROM opcoes_estado WHERE categoria_id = %s ORDER BY exibir_ordem, id", (categoria_id,))
        return cursor.fetchall()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def buscar_canais_aquisicao():
    db = conectar_bd()
    if not db: return []
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT id, nome_exibicao FROM canais_aquisicao WHERE ativo = 1")
        return cursor.fetchall()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def gerar_codigo_rastreio(dados_remetente, numero_protocolo, itens_avaliados):
    ambiente = os.getenv('CORREIOS_AMBIENTE')
    
    if ambiente == "fake":
        logging.info("MODO FAKE ATIVADO: Simulando resposta da API REST dos Correios...")
        codigo_fake = "ET" + str(datetime.datetime.now().strftime('%H%M%S'))
        return codigo_fake, codigo_fake

    empresa = obter_dados_empresa() or {}
    nome_fantasia = empresa.get('nome_fantasia', 'Loja')
    cep_empresa = ''.join(filter(str.isdigit, str(empresa.get('cep', ''))))
    cnpj_empresa = ''.join(filter(str.isdigit, str(empresa.get('cnpj', os.getenv('CORREIOS_CNPJ', '')))))
    cartao_postagem = os.getenv('CORREIOS_CARTAO_POSTAGEM')
    
    cep_cliente = ''.join(filter(str.isdigit, str(dados_remetente.get('cep', ''))))
    cpf_cliente = ''.join(filter(str.isdigit, str(dados_remetente.get('cpf', ''))))

    # --- NOVO: CÁLCULO DINÂMICO DE VALIDADE DA ETIQUETA ---
    try:
        prazo_horas = int(os.getenv('PRAZO_POSTAGEM_HORAS', 72))
        prazo_dias = max(1, prazo_horas // 24)
    except ValueError:
        prazo_dias = 3
        
    # --- ROTEAMENTO PARAMETRIZADO DE CÓDIGOS DE LOGÍSTICA REVERSA ---
    codigo_pac_reverso = os.getenv('CORREIOS_CODIGO_PAC_REVERSO', '03301').strip()
    codigo_sedex_reverso = os.getenv('CORREIOS_CODIGO_SEDEX_REVERSO', '03247').strip()
    
    codigo_servico = codigo_pac_reverso
    if cep_cliente and len(cep_cliente) == 8:
        if int(cep_cliente) < 20000000:
            codigo_servico = codigo_sedex_reverso
            logging.info(f"Roteamento REST: CEP {cep_cliente} classificado como SEDEX Reverso ({codigo_servico})")
        else:
            logging.info(f"Roteamento REST: CEP {cep_cliente} classificado como PAC Reverso ({codigo_servico})")

    peso_total = 0.5
    itens_formatados = []
    
    for item in itens_avaliados:
        qtd = int(item.get('quantidade', 1))
        peso_total += qtd * 0.2
        valor_item = float(item.get('valor_pix_unitario', '0.00'))
        
        itens_formatados.append({
            "conteudo": str(item.get('produto_nome', 'Game Usado'))[:100],
            "quantidade": str(qtd),
            "valor": f"{valor_item:.2f}"
        })

    payload = {
        "codigoServico": codigo_servico,
        "numeroCartaoPostagem": cartao_postagem,
        "observacao": numero_protocolo,
        "logisticaReversa": "S", 
        "embalagem": "N",
        "cienteObjetoNaoProibido": 1,
        "pesoInformado": str(int(peso_total * 1000)),
        "codigoFormatoObjetoInformado": "2", 
        "alturaInformada": "10",
        "larguraInformada": "20",
        "comprimentoInformado": "30",
        
        "remetente": {
            "nome": str(dados_remetente.get('nome', f'Cliente {nome_fantasia}'))[:100],
            "email": str(dados_remetente.get('email', 'contato@mygames.com.br'))[:50], 
            "cpfCnpj": cpf_cliente, 
            "dddCelular": str(dados_remetente.get('telefone', ''))[:2] if len(str(dados_remetente.get('telefone', ''))) > 2 else "11",
            "celular": str(dados_remetente.get('telefone', ''))[2:11] if len(str(dados_remetente.get('telefone', ''))) > 2 else "999999999",
            "endereco": {
                "cep": cep_cliente,
                "logradouro": str(dados_remetente.get('logradouro', ''))[:100],
                "numero": str(dados_remetente.get('numero', ''))[:10],
                "complemento": str(dados_remetente.get('complemento', ''))[:100],
                "bairro": str(dados_remetente.get('bairro', ''))[:100],
                "cidade": str(dados_remetente.get('cidade', ''))[:100],
                "uf": str(dados_remetente.get('uf', ''))[:2]
            }
        },
        
        "destinatario": {
            "nome": nome_fantasia[:100],
            "cpfCnpj": cnpj_empresa,
            "endereco": {
                "cep": cep_empresa,
                "logradouro": str(empresa.get('logradouro', ''))[:100],
                "numero": str(empresa.get('numero', ''))[:10],
                "complemento": str(empresa.get('complemento', ''))[:100],
                "bairro": str(empresa.get('bairro', ''))[:100],
                "cidade": str(empresa.get('cidade', ''))[:100],
                "uf": str(empresa.get('estado_uf', ''))[:2]
            }
        },
        "itensDeclaracaoConteudo": itens_formatados
    }

    token = obter_token_correios() 
    if not token:
        logging.error("Falha ao gerar Token OAuth2 dos Correios.")
        return None, None

    url_api = "https://api.correios.com.br/prepostagem/v1/prepostagens"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    max_tentativas = 2
    for tentativa in range(1, max_tentativas + 1):
        try:
            resp = requests.post(url_api, json=payload, headers=headers, timeout=15)
            
            if resp.status_code in (200, 201):
                dados_resposta = resp.json()
                codigo_rastreio = dados_resposta.get('codigoObjeto')
                e_ticket = dados_resposta.get('eticket', codigo_rastreio)
                
                if codigo_rastreio:
                    logging.info(f"SUCESSO REST! Código de Postagem: {codigo_rastreio}")
                    return e_ticket, codigo_rastreio 
                else:
                    logging.error(f"Sucesso HTTP, mas JSON sem código de rastreio: {resp.text}")
                    return None, None
                    
            elif resp.status_code == 400:
                logging.error(f"Erro 400 - Validação dos Correios: {resp.json().get('msgs', resp.text)}")
                return None, None
            else:
                logging.error(f"Falha na integração REST HTTP {resp.status_code} (tentativa {tentativa}/{max_tentativas}): {resp.text}")

        except Exception as e:
            logging.error(f"Erro de comunicação na API REST dos Correios (tentativa {tentativa}/{max_tentativas}): {e}")

        if tentativa < max_tentativas:
            time.sleep(2)

    return None, None

def enviar_webhook_novo_protocolo(protocolo, cliente, itens_avaliados, total_pix, codigo_rastreio, data_promessa, data_expiracao):
    url_webhook = _limpar_env('N8N_WEBHOOK_URL') or _limpar_env('WEBHOOK_AGENTE_URL_A')
    
    if not url_webhook:
        logging.warning("N8N_WEBHOOK_URL não configurada no .env. Webhook não enviado.")
        return False

    ambiente = _limpar_env('AMBIENTE_EXECUCAO', 'homologacao').lower()
    telefone_limpo = ''.join(filter(str.isdigit, str(cliente.get('whatsapp', ''))))
    telefone_override = ''.join(filter(str.isdigit, _limpar_env('PILOTO_TELEFONE_OVERRIDE')))
    
    if telefone_override:
        telefone_limpo = telefone_override
        logging.info(f"Piloto Override Ativo ({ambiente}): Telefone substituído pelo contato autorizado ({telefone_limpo}).")
    elif ambiente == "homologacao":
        telefone_limpo = "5532998522450"
        logging.info(f"Modo Homologação: Telefone substituído pelo contato de teste autorizado ({telefone_limpo}).")
    
    produtos_formatados = []
    for item in itens_avaliados:
        qtd = int(item.get('quantidade', 1))
        valor_un = float(item.get('valor_pix_unitario', 0.0))
        produtos_formatados.append({
            "nome": str(item.get('produto_nome', 'Produto'))[:500],
            "quantidade": qtd,
            "valor_unitario": valor_un,
            "valor_total": valor_un * qtd
        })

    payload = {
        "evento": "novo_protocolo",
        "dados": {
            "protocolo": str(protocolo)[:100],
            "cliente": str(cliente.get('nome_completo', ''))[:200],
            "email": str(cliente.get('email', '')),
            "telefone": telefone_limpo,
            "valor_total_cotacao": float(total_pix),
            "codigo_rastreio": str(codigo_rastreio)[:100] if codigo_rastreio else "",
            "ambiente": ambiente,
            "data_promessa": str(data_promessa) if data_promessa else "",
            "data_expiracao": str(data_expiracao) if data_expiracao else "",
            "produtos": produtos_formatados
        }
    }

    headers = {
        "Content-Type": "application/json"
    }
    
    token_envio = _limpar_env('N8N_BEARER_TOKEN') or _limpar_env('AGENTE_TOKEN_ENVIO')
    if token_envio:
        headers["Authorization"] = f"Bearer {token_envio}"

    intervalos_retentativa = [60, 300, 900, 3600]
    tentativas = 0
    max_tentativas = len(intervalos_retentativa) + 1

    while tentativas < max_tentativas:
        try:
            logging.info(f"Disparando Webhook (Fluxo A). Tentativa {tentativas + 1}/{max_tentativas}. Protocolo: {protocolo}")
            resposta = requests.post(url_webhook, json=payload, headers=headers, timeout=20)
            
            if resposta.status_code == 200:
                try:
                    json_resp = resposta.json()
                    if json_resp.get("ok") is True:
                        logging.info("Webhook (Fluxo A) enviado e aceito com sucesso pelo N8N.")
                        return True
                    else:
                        logging.warning(f"Webhook (Fluxo A) retornou HTTP 200 sem 'ok=true'. Retorno: {resposta.text}")
                except ValueError:
                    logging.warning(f"Webhook (Fluxo A) retornou HTTP 200, mas o corpo não é JSON válido: {resposta.text}")

            elif resposta.status_code in (400, 401, 403, 404, 409):
                logging.error(f"Erro definitivo do cliente ou segurança (HTTP {resposta.status_code}). Retentativas abortadas. Retorno: {resposta.text}")
                return False

            elif resposta.status_code == 429:
                retry_after = resposta.headers.get("Retry-After")
                espera_atual = int(retry_after) if retry_after else intervalos_retentativa[tentativas]
                logging.warning(f"Too Many Requests (HTTP 429). Aguardando {espera_atual}s.")
                if tentativas < len(intervalos_retentativa):
                    time.sleep(espera_atual)
                    tentativas += 1
                    continue
                else:
                    return False

            else:
                logging.warning(f"Falha ao enviar Webhook (Fluxo A). Status: {resposta.status_code}. Retorno: {resposta.text}")

        except requests.exceptions.Timeout:
            logging.error(f"Timeout ao enviar Webhook (Fluxo A) na tentativa {tentativas + 1}.")
        except requests.exceptions.ConnectionError as ce:
            logging.error(f"Erro de conexão ao enviar Webhook (Fluxo A) na tentativa {tentativas + 1}: {ce}")
        except Exception as e:
            logging.error(f"Erro inesperado ao enviar Webhook (Fluxo A) na tentativa {tentativas + 1}: {e}")

        if tentativas < len(intervalos_retentativa):
            tempo_espera = intervalos_retentativa[tentativas]
            logging.info(f"Aguardando {tempo_espera}s para a próxima retentativa...")
            time.sleep(tempo_espera)
        
        tentativas += 1

    logging.error(f"Esgotadas as {max_tentativas} tentativas do Webhook (Fluxo A) para o protocolo {protocolo}. Evento pendente para reconciliação.")
    return False

# ==============================================================================
# --- INTEGRAÇÃO N8N (GATILHO C2: CANCELAMENTO ATIVO) ---
# ==============================================================================
def cancelar_protocolo_por_webhook(protocolo_str, motivo_cancelamento):
    """
    Localiza o protocolo no banco e altera o seu status para "Cancelado".
    Rejeita a alteração se o protocolo já estiver em estado terminal ("Finalizado", "Cancelado", "Expirado" ou "Recusado") ou se não existir.
    O status_id = 21 é o status mapeado para "Cancelado pelo cliente" na tabela status_protocolos.
    """
    db = conectar_bd()
    if not db: return False
    
    try:
        cursor = db.cursor(dictionary=True)
        
        # 1. Verifica se o protocolo existe e se é elegível para cancelamento
        cursor.execute("SELECT id, status, laudo_tecnico FROM protocolos_recompra WHERE numero_protocolo = %s", (protocolo_str,))
        resultado = cursor.fetchone()
        
        if not resultado:
            logging.warning(f"Webhook C2: Protocolo {protocolo_str} não encontrado na base de dados.")
            return False
            
        if resultado['status'] in ('Finalizado', 'Cancelado', 'Expirado', 'Recusado'):
            logging.warning(f"Webhook C2: Recusa ao cancelar {protocolo_str} pois o mesmo encontra-se com status '{resultado['status']}'.")
            return False

        motivo_texto = f"Cancelamento via Agente de WhatsApp. Motivo: {motivo_cancelamento}" if motivo_cancelamento else "Cancelamento via Agente de WhatsApp."
        laudo_atual = (resultado.get('laudo_tecnico') or '').strip()
        novo_laudo = f"{laudo_atual}\n{motivo_texto}".strip() if laudo_atual else motivo_texto

        # 2. Executa o UPDATE (sincroniza o status enum para 'Cancelado', status_id para 21 e grava o motivo)
        sql_update = """UPDATE protocolos_recompra 
                        SET status = 'Cancelado', status_id = 21, laudo_tecnico = %s 
                        WHERE numero_protocolo = %s"""
        cursor.execute(sql_update, (novo_laudo, protocolo_str))

        # 3. Registra o evento na trilha de auditoria atribuído ao usuário de serviço webhooks_n8n
        cursor.execute(
            """INSERT INTO historico_status_protocolo (protocolo_id, status_id, usuario_admin_id, data_alteracao)
               VALUES (%s, 21, COALESCE((SELECT id FROM usuarios_admin WHERE usuario_login = 'webhooks_n8n' LIMIT 1), (SELECT id FROM usuarios_admin ORDER BY id ASC LIMIT 1)), NOW())""",
            (resultado['id'],)
        )
        db.commit()
        
        logging.info(f"Webhook C2: Protocolo {protocolo_str} cancelado com sucesso. Motivo: {motivo_cancelamento}")
        
        return True
        
    except Error as e:
        logging.error(f"Erro no banco de dados ao tentar cancelar o protocolo {protocolo_str}: {e}")
        return False
    finally:
        if db and db.is_connected():
            cursor.close()
            db.close()

# ==============================================================================
# --- INTEGRAÇÃO N8N (REPESCAGEM: REAGENDAMENTO DE POSTAGEM) ---
# ==============================================================================
def reagendar_protocolo_por_webhook(protocolo_str, nova_data_str):
    """
    Atualiza o protocolo para status_id = 24 (Reagendado - Aguardando postagem),
    validando que nova_data_str (DD/MM/AAAA) seja igual ou posterior à data atual (America/Sao_Paulo).
    Grava a tag estruturada [REAGENDADO_ATE: AAAA-MM-DD] no laudo_tecnico e registra histórico.
    """
    try:
        dt_nova = datetime.datetime.strptime(str(nova_data_str).strip(), "%d/%m/%Y").date()
        hoje_sp = datetime.datetime.now(ZoneInfo("America/Sao_Paulo")).date()
        if dt_nova < hoje_sp:
            return {"sucesso": False, "codigo_http": 400, "detalhe": "Data inválida ou anterior à data atual"}
    except (ValueError, TypeError):
        return {"sucesso": False, "codigo_http": 400, "detalhe": "Data inválida ou anterior à data atual"}

    db = conectar_bd()
    if not db:
        return {"sucesso": False, "codigo_http": 500, "detalhe": "Erro interno de conexão com banco de dados"}

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, status, status_id, laudo_tecnico FROM protocolos_recompra WHERE numero_protocolo = %s",
            (protocolo_str,)
        )
        resultado = cursor.fetchone()

        if not resultado:
            logging.warning(f"Webhook Reagendar: Protocolo {protocolo_str} não encontrado.")
            return {"sucesso": False, "codigo_http": 404, "detalhe": "Protocolo não encontrado"}

        if resultado['status'] in ('Finalizado', 'Cancelado', 'Expirado', 'Recusado'):
            logging.warning(f"Webhook Reagendar: Conflito para {protocolo_str} com status '{resultado['status']}'.")
            return {"sucesso": False, "codigo_http": 409, "status_atual": resultado['status']}

        if resultado.get('status_id') not in (1, 23, 24, 25):
            logging.warning(f"Webhook Reagendar: Protocolo {protocolo_str} já avançou na esteira (status_id={resultado.get('status_id')}).")
            return {"sucesso": False, "codigo_http": 409, "status_atual": "Postado/Em Análise"}

        data_iso = dt_nova.strftime("%Y-%m-%d")
        data_br = dt_nova.strftime("%d/%m/%Y")
        tag_reagendamento = f"[REAGENDADO_ATE: {data_iso}]"

        laudo_atual = (resultado.get('laudo_tecnico') or '').strip()
        laudo_limpo = re.sub(r'\[REAGENDADO_ATE:\s*\d{4}-\d{2}-\d{2}\]', '', laudo_atual).strip()
        nota_log = f"{tag_reagendamento} Postagem reagendada via Agente WhatsApp para {data_br}."
        novo_laudo = f"{laudo_limpo}\n{nota_log}".strip() if laudo_limpo else nota_log

        cursor.execute(
            "UPDATE protocolos_recompra SET status_id = 24, laudo_tecnico = %s WHERE id = %s",
            (novo_laudo, resultado['id'])
        )
        cursor.execute(
            """INSERT INTO historico_status_protocolo (protocolo_id, status_id, usuario_admin_id, data_alteracao)
               VALUES (%s, 24, COALESCE((SELECT id FROM usuarios_admin WHERE usuario_login = 'webhooks_n8n' LIMIT 1), (SELECT id FROM usuarios_admin ORDER BY id ASC LIMIT 1)), NOW())""",
            (resultado['id'],)
        )
        db.commit()

        logging.info(f"Webhook Reagendar: Protocolo {protocolo_str} reagendado até {data_br} (status_id=24).")
        return {"sucesso": True, "codigo_http": 200, "nova_data_prevista": data_br}

    except Error as e:
        logging.error(f"Erro no banco de dados ao reagendar protocolo {protocolo_str}: {e}")
        return {"sucesso": False, "codigo_http": 500, "detalhe": "Erro interno ao atualizar banco de dados"}
    finally:
        if db and db.is_connected():
            cursor.close()
            db.close()

# ==============================================================================
# --- INTEGRAÇÃO N8N (REPESCAGEM: FALTA DE CONTATO / CARÊNCIA) ---
# ==============================================================================
def registrar_falta_contato_por_webhook(protocolo_str):
    """
    Atualiza o protocolo para status_id = 25 (Aguardando postagem (Carência)),
    registrando a data/hora na tabela historico_status_protocolo para contagem dos dias de carência.
    """
    try:
        dias_carencia = int(_limpar_env('PRAZO_CARENCIA_EXPIRACAO_DIAS', '10'))
    except ValueError:
        dias_carencia = 10

    db = conectar_bd()
    if not db:
        return {"sucesso": False, "codigo_http": 500, "detalhe": "Erro interno de conexão com banco de dados"}

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, status, status_id, laudo_tecnico FROM protocolos_recompra WHERE numero_protocolo = %s",
            (protocolo_str,)
        )
        resultado = cursor.fetchone()

        if not resultado:
            logging.warning(f"Webhook Falta Contato: Protocolo {protocolo_str} não encontrado.")
            return {"sucesso": False, "codigo_http": 404, "detalhe": "Protocolo não encontrado"}

        if resultado['status'] in ('Finalizado', 'Cancelado', 'Expirado', 'Recusado'):
            logging.warning(f"Webhook Falta Contato: Conflito para {protocolo_str} com status '{resultado['status']}'.")
            return {"sucesso": False, "codigo_http": 409, "status_atual": resultado['status']}

        if resultado.get('status_id') not in (1, 23, 24, 25):
            logging.warning(f"Webhook Falta Contato: Protocolo {protocolo_str} já avançou na esteira (status_id={resultado.get('status_id')}).")
            return {"sucesso": False, "codigo_http": 409, "status_atual": "Postado/Em Análise"}

        laudo_atual = (resultado.get('laudo_tecnico') or '').strip()
        nota_log = f"Falta de contato após 3 tentativas (Agente WhatsApp). Iniciada carência de {dias_carencia} dias corridos."
        novo_laudo = f"{laudo_atual}\n{nota_log}".strip() if laudo_atual else nota_log

        cursor.execute(
            "UPDATE protocolos_recompra SET status_id = 25, laudo_tecnico = %s WHERE id = %s",
            (novo_laudo, resultado['id'])
        )
        cursor.execute(
            """INSERT INTO historico_status_protocolo (protocolo_id, status_id, usuario_admin_id, data_alteracao)
               VALUES (%s, 25, COALESCE((SELECT id FROM usuarios_admin WHERE usuario_login = 'webhooks_n8n' LIMIT 1), (SELECT id FROM usuarios_admin ORDER BY id ASC LIMIT 1)), NOW())""",
            (resultado['id'],)
        )
        db.commit()

        logging.info(f"Webhook Falta Contato: Protocolo {protocolo_str} movido para carência de {dias_carencia} dias (status_id=25).")
        return {"sucesso": True, "codigo_http": 200, "dias_carencia": dias_carencia}

    except Error as e:
        logging.error(f"Erro no banco de dados ao registrar falta de contato do protocolo {protocolo_str}: {e}")
        return {"sucesso": False, "codigo_http": 500, "detalhe": "Erro interno ao atualizar banco de dados"}
    finally:
        if db and db.is_connected():
            cursor.close()
            db.close()# ==============================================================================
# PROJETO: MyGames
# MÓDULO: engine.py
# DATA DE CRIAÇÃO: 28/05/2026
# TÍTULO: Motor de Regras e Integração de Banco de Dados
# FUNÇÃO: Módulo core do sistema responsável por toda a camada de persistência 
# de dados (MySQL), cálculos de perícia (depreciação de valores), integração com 
# APIs externas (IBGE) e envio de comunicações automatizadas (e-mail). Orquestra 
# a lógica entre o front-end e o banco de dados.
#
# HISTÓRICO DE ALTERAÇÕES:
# - 28/05/2026: Inclusão do cabeçalho padrão de documentação.
# - 29/05/2026: Implementação do multiplicador de preço por região de atendimento.
# - 29/05/2026: Exibição do bônus/ajuste regional no corpo do e-mail de resumo.
# - 29/05/2026: Inclusão da política de avaliação física presencial no corpo do e-mail.
# - 30/05/2026: Correção na função salvar_lead com lógica de UPSERT baseada em CPF para evitar duplicação de cadastros.
# - 02/06/2026: Remoção da exibição visual do bônus regional e preços riscados no corpo do e-mail.
# - 02/06/2026: Adição da função salvar_feedback_recusa para o fluxo V2.9.
# - 02/06/2026: Inclusão do valor total do lote no início do corpo do e-mail (enviar_email_resumo).
# - 04/06/2026: Inclusão do parâmetro quantidade na função calcular_cotacao_final para multiplicação correta de múltiplos itens.
# - 09/06/2026: Implementação da função de integração com API dos Correios (Logística Reversa) para validação via log.
# - 10/06/2026: Inclusão do interceptador Mock 'fake' e integração automática da logística reversa na criação do protocolo.
# - 10/06/2026: Hotfix na função calcular_cotacao_final para corrigir digitação no nome da coluna (fator_depreciacao).
# - 10/06/2026: Formatação e inserção dos dados de postagem (e-ticket e rastreio) no corpo do e-mail de resumo.
# - 11/06/2026: Inclusão de status_id = 1 na função finalizar_proposta.
# - 13/06/2026: Migração da integração dos Correios para arquitetura SOAP/XML. Inclusão de roteamento dinâmico de serviço (PAC/SEDEX) por faixa de CEP.
# - 15/06/2026: Inclusão da função obter_dados_empresa para corrigir o AttributeError na geração do protocolo mobile.
# - 16/06/2026: Dinamização dos dados do remetente (e-mail e nome fantasia) no envio de e-mails, buscando da tabela dados_empresa com LIMIT 1.
# - 16/06/2026: Inclusão de formataddr para mascarar o remetente oficial do GMail com o Nome Fantasia da empresa na caixa de entrada do cliente.
# - 16/06/2026: Correção de autenticação WS-Security na integração SOAP dos Correios e roteamento dinâmico de URL de homologação/produção.
# - 16/06/2026: Ajuste na URL de homologação da integração Correios (adição do sufixo ?wsdl) para resolver erro HTTP 404.
# - 19/06/2026: Refatoração da função gerar_logistica_reversa para integração com o Portal Postal via SOAP (PrePostagemXml) e ajuste na chamada em finalizar_proposta.
# - 20/06/2026: Remoção da exibição do E-Ticket no corpo do e-mail de resumo e atualização das instruções de postagem.
# - 23/06/2026: Implementação da dupla barreira de validação em calcular_cotacao_final (Backend Business Rules).
# - 23/06/2026: Adição do xml.sax.saxutils (escape) para sanitização rigorosa de caracteres especiais na integração dos Correios.
# - 26/06/2026: Validação da dinamização do nome fantasia no e-mail (enviar_email_resumo) e remoção de strings "MyGames" hardcoded na integração dos Correios.
# - 26/06/2026: Refatoração da função enviar_email_resumo para formato HTML rico, aplicando o template de cópia do PDF (com negritos e caixa alta) e listagem dinâmica de produtos.
# - 02/07/2026: Correção na função registrar_item_periciado substituindo a coluna inexistente 'quantidade' por 'qtd_declarada' no INSERT do banco de dados.
# - 04/07/2026: Atualização da dupla barreira em calcular_cotacao_final para permitir consoles desbloqueados específicos (PS1, PS2 e PS Vita).
# - 04/07/2026: Integração do campo valor_cred_base nas funções calcular_cotacao_final e buscar_produtos_por_categoria.
# - 05/07/2026: Correção na função enviar_email_resumo para multiplicar o valor unitário pela quantidade do item na listagem do e-mail.
# - 07/07/2026: Refatoração na função calcular_cotacao_final para remover a multiplicação por quantidade, garantindo o retorno estrito do valor unitário.
# - 09/07/2026: Refatoração na função enviar_email_resumo para remover credenciais SMTP hardcoded e parametrizar consumo seguro via variáveis de ambiente (.env).
# - 27/07/2026: Substituição da terminologia 'Logística Reversa' por 'Código de Rastreio', e formatação/exibição do CEP de destino no e-mail.
# - 27/07/2026: Implementação da Solução "Modo 1" (Workaround Portal Postal): Remoção da tag <reversa>1</reversa>. Empresa alocada na raiz (Destinatário) para viabilizar chave de busca por CEP no balcão, resultando em etiqueta espelhada. Cliente alocado no bloco <remetente>.
# - 28/07/2026: AJUSTE FINAL: Adição da tag <cartao_postagem>, <peso> e <dimensoes> para garantir faturamento no contrato e não reprovação do Portal Postal. Mantido Modo Espelhado.
# - 23/10/2026: Remoção da função consultar_municipios_ibge() e rotinas de cache, pois a busca foi descentralizada para o front-end, aliviando o servidor.
# - 23/10/2026: Implementação da função enviar_webhook_novo_protocolo para integração com o Agente de WhatsApp (Fluxo A), consumindo parâmetros dinâmicos do .env.
# - 24/10/2026: Refatoração da função gerar_codigo_rastreio para consumir a API REST/JSON dos Correios (Pré-postagem V1). Inclusão do mecanismo de autenticação OAuth2 (obter_token_correios) e remoção das bibliotecas XML.
# - 24/10/2026: Correção de validações PPN da API REST dos Correios: injeção de CPF/CNPJ obrigatórios, ajuste de logisticaReversa para 'N', formatação do cienteObjetoNaoProibido como numérico e formato de caixa (2).
# - 29/10/2026: Integração dinâmica do webhook (Gatilho A) na finalização da proposta utilizando processamento assíncrono (Thread).
# - 29/10/2026: Adição de sobreposição (override) de telefone (5532998522450) no enviar_webhook_novo_protocolo exclusivo para ambiente de homologação.
# - 04/11/2026: Atualização da função finalizar_proposta e enviar_webhook_novo_protocolo para inclusão de data_promessa e data_expiracao no payload do Gatilho A (N8N).
# - 04/11/2026: Padronização total do e-mail com tabelas HTML para alinhamento absoluto dos dois pontos e formatação de negritos nos dados de postagem e itens.
# - 06/11/2026: Migração da integração dos Correios de SOAP para REST API V1 com Logística Reversa parametrizada e injeção de e-mail (PPN-252) e cálculo dinâmico do prazoValidadePrePostagem com base no .env.
# - 06/11/2026: Remoção das instruções ao atendente no e-mail de resumo de desenvolvimento.
# - 06/11/2026: Refatoração visual do e-mail do cliente, removendo o CEP de Destino e ajustando o texto de instruções de postagem (Logística Reversa).
# - 09/11/2026: Criação da função cancelar_protocolo_por_webhook para integração do Gatilho C2 (Cancelamento via WhatsApp).
# - 09/11/2026: Ajuste na função cancelar_protocolo_por_webhook para apontar o status_id = 17 (Cancelado pelo cliente).
# - 09/11/2026 (TESTE GATILHO C1): Data de expiração fixa ("08/11/2026") injetada temporariamente no webhook (Gatilho A) para validar regra do N8N.
# - 10/11/2026: Limpeza de código removendo mocks de testes de duplicidade e expiração fixa no webhook (Gatilho A).
# - 11/11/2026: Implementação de política de retentativas (backoff 1m, 5m, 15m, 60m) na função enviar_webhook_novo_protocolo conforme contrato N8N de produção.
# - 13/11/2026: Padronização e sanitização da leitura de variáveis .env (N8N_WEBHOOK_URL, N8N_BEARER_TOKEN, AMBIENTE_EXECUCAO, PILOTO_TELEFONE_OVERRIDE) em enviar_webhook_novo_protocolo e registro de motivo no cancelamento via webhook C2.
# - 16/11/2026: Atualização da função cancelar_protocolo_por_webhook para gravar status = 'Cancelado' (novo valor do ENUM) juntamente com status_id = 17 e validar estados terminais ('Finalizado', 'Cancelado', 'Expirado', 'Recusado').
# - 21/11/2026: Implementação das funções reagendar_protocolo_por_webhook (status_id = 20) e registrar_falta_contato_por_webhook (status_id = 21) para o fluxo de repescagem pós-expiração com o N8N.
# - 23/11/2026: Correção do usuario_admin_id (de NULL para 1) nos inserts de historico_status_protocolo das funções de repescagem.
# - 24/11/2026: Realinhamento dos IDs de status para compatibilidade com a base de produção (Cancelado pelo cliente=21, Reagendado=24, Carência=25; elegibilidade de repescagem=1, 23, 24, 25).
# - 27/11/2026: Substituição do usuario_admin_id fixo (1) por subconsulta dinâmica do primeiro administrador válido nos inserts de historico_status_protocolo das funções de repescagem.
# - 28/11/2026: Direcionamento do usuario_admin_id para o usuário de serviço dedicado webhooks_n8n (com fallback seguro) nas funções de webhook C2 e repescagem, incluindo registro de histórico no cancelamento C2.
# - 01/12/2026: Bloqueio de gravação de protocolo e disparo do Gatilho A em finalizar_proposta quando a API dos Correios falhar (sem codigo_rastreio/e_ticket), adição de 1 retentativa rápida em gerar_codigo_rastreio e normalização de DDI 55 no telefone do Gatilho A.
# ==============================================================================

import mysql.connector
from mysql.connector import Error
from decimal import Decimal
import datetime
from zoneinfo import ZoneInfo
import time
import smtplib
import json
import re
import requests
import base64
import logging
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr 
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - [CORREIOS] %(levelname)s - %(message)s')

TOKEN_CACHE = {"token": None, "expira_em": None}

def _limpar_env(chave, padrao=''):
    valor = os.getenv(chave)
    if valor is None:
        return padrao
    return str(valor).strip().strip('"').strip("'").strip()

def obter_token_correios():
    global TOKEN_CACHE
    
    cliente_id = os.getenv('CORREIOS_CLIENT_ID', '').strip()
    cliente_secret = os.getenv('CORREIOS_CLIENT_SECRET', '').strip()
    cartao_postagem = os.getenv('CORREIOS_CARTAO_POSTAGEM', '').strip()
    
    if not cliente_id or not cliente_secret:
        logging.error("Credenciais CORREIOS_CLIENT_ID ou CORREIOS_CLIENT_SECRET ausentes no .env")
        return None

    if TOKEN_CACHE["token"] and TOKEN_CACHE["expira_em"] and TOKEN_CACHE["expira_em"] > datetime.datetime.now() + datetime.timedelta(minutes=5):
        return TOKEN_CACHE["token"]

    url_token = "https://api.correios.com.br/token/v1/autentica/cartaopostagem"
    auth_str = f"{cliente_id}:{cliente_secret}"
    auth_base64 = base64.b64encode(auth_str.encode("utf-8")).decode("utf-8")
    
    headers = {
        "Authorization": f"Basic {auth_base64}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    
    payload = {"numero": cartao_postagem}
    
    try:
        resp = requests.post(url_token, json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        token = data.get("token") or data.get("access_token")
        TOKEN_CACHE["token"] = token
        TOKEN_CACHE["expira_em"] = datetime.datetime.now() + datetime.timedelta(seconds=data.get("expires_in", 28800))
        return token
    except requests.exceptions.RequestException as e:
        logging.error(f"Erro na API de autenticação Correios: {e}")
        return None

def conectar_bd():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT")),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASS"),
            database=os.getenv("DB_NAME")
        )
        return connection
    except Error as e:
        print(f"ERRO CRÍTICO: Falha na conexão com o MySQL: {e}")
        return None

def salvar_lead(dados):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        whatsapp = ''.join(filter(str.isdigit, str(dados['whatsapp'])))
        cpf = ''.join(filter(str.isdigit, str(dados.get('cpf', '')))) if dados.get('cpf') else None
        cep = ''.join(filter(str.isdigit, str(dados.get('cep', '')))) if dados.get('cep') else None

        cliente_existente_id = None

        if cpf:
            cursor.execute("SELECT id FROM clientes_usuarios WHERE cpf = %s LIMIT 1", (cpf,))
            res = cursor.fetchone()
            if res:
                cliente_existente_id = res['id']

        if cliente_existente_id:
            sql_update = """UPDATE clientes_usuarios SET 
                            nome_completo = %s, email = %s, whatsapp = %s, 
                            cidade = %s, estado_nome = %s, estado_uf = %s, 
                            origem_lead = %s, cep = COALESCE(%s, cep)
                            WHERE id = %s"""
            cursor.execute(sql_update, (
                dados['nome_completo'], dados['email'], whatsapp, 
                dados['cidade'], dados.get('estado_nome'), dados.get('estado_uf'), 
                dados['origem_lead'], cep, cliente_existente_id
            ))
            db.commit()
            return cliente_existente_id
        else:
            sql_insert = """INSERT INTO clientes_usuarios 
                     (nome_completo, email, whatsapp, cidade, estado_nome, estado_uf, origem_lead, cpf, cep) 
                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(sql_insert, (
                dados['nome_completo'], dados['email'], whatsapp, 
                dados['cidade'], dados.get('estado_nome'), dados.get('estado_uf'), 
                dados['origem_lead'], cpf, cep
            ))
            db.commit()
            return cursor.lastrowid

    except Error as e:
        print(f"ERRO: Falha ao persistir lead: {e}")
        return None
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_cliente(cliente_id):
    db = conectar_bd()
    if not db: return {}
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT * FROM clientes_usuarios WHERE id = %s", (cliente_id,))
        return cursor.fetchone() or {}
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_cliente_por_cpf(cpf_num):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT * FROM clientes_usuarios WHERE cpf = %s", (cpf_num,))
        return cursor.fetchone()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def atualizar_cadastro_completo(cliente_id, dados):
    db = conectar_bd()
    if not db: return False
    try:
        cursor = db.cursor()
        cpf = ''.join(filter(str.isdigit, str(dados.get('cpf', ''))))
        cep = ''.join(filter(str.isdigit, str(dados.get('cep', ''))))
        whatsapp = ''.join(filter(str.isdigit, str(dados.get('whatsapp', ''))))
        sql = "UPDATE clientes_usuarios SET cpf = %s, cep = %s, whatsapp = %s, endereco = %s, numero = %s, complemento = %s, bairro = %s, chave_pix = %s WHERE id = %s"
        cursor.execute(sql, (cpf, cep, whatsapp, dados.get('endereco'), dados.get('numero'), dados.get('complemento'), dados.get('bairro'), dados.get('chave_pix'), cliente_id))
        db.commit()
        return True
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_produto_por_id(produto_id):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT * FROM catalogo_mestre WHERE id = %s", (produto_id,))
        return cursor.fetchone()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def calcular_cotacao_final(produto_id, estado_id, multiplicador_regiao=1.00, quantidade=1, pergunta_extra=""):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        produto = obter_produto_por_id(produto_id)
        if not produto: return None
        
        cursor.execute("SELECT descricao, fator_depreciacao FROM opcoes_estado WHERE id = %s", (estado_id,))
        estado = cursor.fetchone()
        
        categoria_id_str = str(produto.get('categoria_id'))
        texto_estado = estado['descricao'].lower() if estado and estado.get('descricao') else ""
        texto_extra = str(pergunta_extra).lower()
        
        if categoria_id_str == '1':
            if 'não funciona' in texto_estado:
                raise ValueError("Item recusado pela regra de negócio: Console não funciona.")
            if 'desbloqueado' in texto_extra:
                nome_lower = produto.get('nome_produto', '').lower()
                excecoes = ['ps1', 'playstation 1', 'ps2', 'playstation 2', 'vita']
                if not any(exc in nome_lower for exc in excecoes):
                    raise ValueError("Item recusado pela regra de negócio: Este modelo de console não é aceito desbloqueado.")
        elif categoria_id_str == '2':
            if 'pirata' in texto_extra:
                raise ValueError("Item recusado pela regra de negócio: Controle não original.")
        elif categoria_id_str == '4':
            if 'não funciona' in texto_estado:
                raise ValueError("Item recusado pela regra de negócio: Jogo não funciona.")
        elif categoria_id_str == '3':
            if 'pirata' in texto_extra:
                raise ValueError("Item recusado pela regra de negócio: Acessório não original.")
        
        fator_raw = estado['fator_depreciacao'] if estado and estado.get('fator_depreciacao') is not None else 1.0
        fator = Decimal(str(fator_raw).replace(',', '.'))
        multiplicador = Decimal(str(multiplicador_regiao))
        
        base_pix_raw = produto['valor_pix_base'] if produto.get('valor_pix_base') is not None else 0.0
        base_cred_raw = produto['valor_cred_base'] if produto.get('valor_cred_base') is not None else 0.0
        
        valor_unitario_pix = Decimal(str(base_pix_raw).replace(',', '.')) * fator * multiplicador
        valor_unitario_cred = Decimal(str(base_cred_raw).replace(',', '.')) * fator * multiplicador
        
        return {
            "produto": produto['nome_produto'], 
            "valor_final": float(valor_unitario_pix),
            "valor_final_pix": float(valor_unitario_pix),
            "valor_final_cred": float(valor_unitario_cred),
            "multiplicador_aplicado": float(multiplicador_regiao),
            "quantidade_considerada": int(quantidade)
        }
    
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def registrar_item_periciado(protocolo_id, item):
    db = conectar_bd()
    if not db: return False
    try:
        cursor = db.cursor(dictionary=True)
        sql = "INSERT INTO itens_periciados (protocolo_id, produto_id, qtd_declarada, fotos_json, comentarios, valor_pix_unitario, valor_cred_unitario) VALUES (%s, %s, %s, %s, %s, %s, %s)"
        cursor.execute(sql, (
            protocolo_id, 
            item['produto_id'], 
            item.get('quantidade', 1), 
            item.get('fotos_json'), 
            item.get('comentarios', ''), 
            item['valor_pix_unitario'], 
            item['valor_cred_unitario']
        ))
        db.commit()
        return True
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_dados_empresa():
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM dados_empresa LIMIT 1")
        resultado = cursor.fetchone()
        if not resultado:
            print("AVISO: A tabela 'dados_empresa' está vazia no banco de dados!")
        return resultado
    except Exception as e:
        print(f"Erro ao buscar dados da empresa: {e}")
        return None
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def enviar_email_resumo(cliente, dados_email, itens_avaliados):
    try:
        empresa = obter_dados_empresa()
        nome_fantasia = empresa.get('nome_fantasia', 'Loja') if empresa else 'Loja'
        cartao_postagem = os.getenv('CORREIOS_CARTAO_POSTAGEM', '')
        
        cep_bruto = ''.join(filter(str.isdigit, str(empresa.get('cep', '')))) if empresa else ''
        cep_empresa_formatado = f"{cep_bruto[:5]}-{cep_bruto[5:]}" if len(cep_bruto) == 8 else cep_bruto

        remetente_login = os.getenv('EMAIL_USER')
        senha = os.getenv('EMAIL_PASS')
        host_smtp = os.getenv('EMAIL_HOST')
        porta_smtp = int(os.getenv('EMAIL_PORT', 587))
        
        msg = MIMEMultipart('alternative')
        msg['From'] = formataddr((nome_fantasia, remetente_login))
        msg['To'] = cliente['email']
        msg['Subject'] = f"Confirmação {nome_fantasia} - Protocolo {dados_email['protocolo']}"

        # --- ITENS INCLUÍDOS ALINHADOS POR TABELA ---
        html_itens_linhas = ""
        tem_analise_manual = False
        
        for item in itens_avaliados:
            quantidade = int(item.get('quantidade', 1))
            nome_prod = f"{item.get('produto_nome')} (Qtd: {quantidade})"
            
            if item.get('is_outros'):
                valor_str = "Sob Consulta"
                tem_analise_manual = True
            else:
                valor_final = float(item['valor_pix_unitario']) * quantidade
                valor_str = f"R$ {valor_final:.2f}"
                
            html_itens_linhas += f"""
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Produto</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;">{nome_prod}</td>
                </tr>
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Valor</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;">{valor_str}</td>
                </tr>
                <tr><td colspan="3" style="padding: 5px 0;"></td></tr>
            """

        html_itens = f"""
        <p><strong>ÍTENS INCLUÍDOS NA VENDA:</strong></p>
        <table style="font-family: Arial, sans-serif; font-size: 14px; color: #333; border-collapse: collapse; margin-bottom: 15px;">
            {html_itens_linhas}
        </table>
        """

        aviso_manual_html = ""
        if tem_analise_manual:
            aviso_manual_html = """
            <br>
            <p><strong>AVISO SOBRE ITENS SOB CONSULTA:</strong></p>
            <p>Notamos que o seu lote contém itens que não estão cadastrados em nosso sistema padrão. 
            Nossa equipe técnica avaliará as informações e fotos enviadas, e entrará em contato 
            com você em até 24 hours úteis para apresentar a oferta final destes itens.</p>
            <br>
            """

        html_logistica = ""
        if dados_email.get('codigo_rastreio'):
            data_promessa_str = dados_email.get('data_promessa', '')
            data_expiracao_str = dados_email.get('data_expiracao', '')
            
            alerta_atencao_html = f"""
            <div style="background-color: #fff3f3; border-left: 4px solid #d32f2f; padding: 12px; margin: 15px 0;">
                <p style="color: #d32f2f; margin: 0 0 8px 0; font-weight: bold;">ATENÇÃO!</p>
                <p style="color: #333; margin: 0 0 6px 0;">Conforme agendamento, a sua postagem está prevista para o dia <strong>{data_promessa_str}</strong>.</p>
                <p style="color: #333; margin: 0 0 6px 0;">Para garantir o valor desta oferta, a postagem deve ser realizada nos Correios no máximo até o dia <strong>{data_expiracao_str}</strong>.</p>
                <p style="color: #333; margin: 0; font-weight: bold;">Você não deve realizar nenhum pagamento. O custo do envio é por nossa conta!</p>
            </div>
            """
            
            # --- DADOS DE POSTAGEM ALINHADOS POR TABELA E NEGRITOS AJUSTADOS ---
            html_logistica = f"""
            {alerta_atencao_html}
            <p><strong>DADOS DE POSTAGEM:</strong></p>
            <table style="font-family: Arial, sans-serif; font-size: 14px; color: #333; border-collapse: collapse; margin-bottom: 15px;">
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Código de Postagem</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;"><strong>{dados_email['codigo_rastreio']}</strong></td>
                </tr>
            </table>
            <p>O próximo passo é você embalar todos os itens numa caixa e se dirigir a unidade dos CORREIOS mais próxima com o código de postagem: <strong>{dados_email['codigo_rastreio']}</strong>.</p>
            """

        # --- CABEÇALHO COM TABELA PARA ALINHAMENTO PERFEITO DOS DOIS PONTOS ---
        corpo_html = f"""
        <div style="font-family: Arial, sans-serif; font-size: 14px; color: #333; line-height: 1.5;">
            <p>Olá {cliente['nome_completo']},</p>
            <p>Muito obrigado por realizar a venda de seu Game Usado para a <strong>{nome_fantasia}</strong>!</p>
            <p>Segue seu protocolo abaixo para acompanhamento do processo:</p>
            
            <table style="font-family: Arial, sans-serif; font-size: 14px; color: #333; border-collapse: collapse; margin-bottom: 15px;">
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Protocolo</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;"><strong>{dados_email['protocolo']}</strong></td>
                </tr>
                <tr>
                    <td style="padding: 2px 0; vertical-align: top;">Valor Total do Lote (PIX)</td>
                    <td style="padding: 2px 8px; vertical-align: top;">:</td>
                    <td style="padding: 2px 0; vertical-align: top;"><strong>R$ {dados_email.get('total_pix', 0.0):.2f}</strong></td>
                </tr>
            </table>
            
            {html_logistica}
            
            {html_itens}
            
            {aviso_manual_html}
            
            <p>Assim que recebermos os itens, os mesmos passarão pela nossa <strong>PERÍCIA TÉCNICA</strong> e vamos te enviar o <strong>LAUDO</strong> e realizar o <strong>PAGAMENTO</strong> em até 48 hours úteis após o envio deste laudo.</p>
            <p>Caso haja qualquer divergência nas informações ou falha encontrada na perícia, nossa equipe entrará em contato com você!</p>
            
            <p><strong>POLÍTICA DE AVALIAÇÃO FÍSICA:</strong><br>
            Lembramos que as cotações acima são pré-avaliações baseadas nas informações fornecidas e considerando os produtos em perfeito estado de funcionamento sem itens faltantes.<br><br>
            A aprovação da oferta e o pagamento final estão sujeitos à conferência e avaliação técnica presencial pela nossa equipe, assim que os produtos forem recebidos em nossa empresa via Correios.</p>
            
            <p>A <strong>{nome_fantasia}</strong> atua a mais de 34 anos no mercado tendo atendido dezenas de milhares de clientes satisfeitos.</p>
            <p>É grande prazer tê-lo como nosso cliente.</p>
            
            <br>
            <p>Atenciosamente,<br>Equipe <strong>{nome_fantasia}</strong></p>
        </div>
        """
            
        msg.attach(MIMEText(corpo_html, 'html', 'utf-8'))
        
        server = smtplib.SMTP(host_smtp, porta_smtp)
        server.starttls()
        server.login(remetente_login, senha)
        server.send_message(msg)
        server.quit()
        return True
    except Exception as e: 
        import traceback
        logging.error(f"FALHA CRÍTICA NO SMTP: {str(e)}")
        logging.error(traceback.format_exc())
        return False

def finalizar_proposta(dados_proposta):
    db = conectar_bd()
    if not db: return None
    try:
        cursor = db.cursor()
        agora = datetime.datetime.now()
        protocolo = f"MG-{agora.year}-{dados_proposta['cliente_id']}-{agora.strftime('%H%M%S')}"
        
        canal_id = dados_proposta.get('canal_aquisicao_id')
        cliente = obter_cliente(dados_proposta['cliente_id'])
        
        dados_remetente = {
            "nome": cliente.get('nome_completo', ''),
            "email": cliente.get('email', ''), 
            "cep": cliente.get('cep', ''),
            "logradouro": cliente.get('endereco', ''),
            "numero": cliente.get('numero', ''),
            "complemento": cliente.get('complemento', ''),
            "bairro": cliente.get('bairro', ''),
            "cidade": cliente.get('cidade', ''),
            "uf": cliente.get('estado_uf', ''),
            "ddd": "11",  
            "telefone": cliente.get('whatsapp', ''),
            "cpf": cliente.get('cpf', '') 
        }
        
        itens_avaliados = dados_proposta.get('itens', [])
        if not itens_avaliados:
            itens_avaliados = [{'produto_nome': 'Produtos Diversos', 'quantidade': 1, 'valor_pix_unitario': 0.00}]
            
        e_ticket, codigo_rastreio = gerar_codigo_rastreio(dados_remetente, protocolo, itens_avaliados)
        
        # Trava de integridade: não grava protocolo sem etiqueta válida dos Correios
        if not codigo_rastreio or not e_ticket:
            logging.error(f"Protocolo {protocolo} abortado antes da gravação: API dos Correios não retornou código de rastreio.")
            return {
                "erro_correios": True,
                "e_ticket": None,
                "codigo_rastreio": None
            }

        sql = """INSERT INTO protocolos_recompra 
                  (cliente_id, numero_protocolo, status, status_id, valor_total_pix, valor_total_credito, data_criacao, canal_aquisicao_id, e_ticket, codigo_rastreio) 
                  VALUES (%s, %s, 'Aberto', 1, %s, %s, NOW(), %s, %s, %s)"""
        
        cursor.execute(sql, (
            dados_proposta['cliente_id'], 
            protocolo, 
            dados_proposta['total_pix'], 
            dados_proposta['total_cred'], 
            canal_id,
            e_ticket,
            codigo_rastreio
        ))
        
        p_id = cursor.lastrowid
        db.commit()
        
        try:
            threading.Thread(
                target=enviar_webhook_novo_protocolo,
                args=(
                    protocolo, 
                    cliente, 
                    itens_avaliados, 
                    dados_proposta['total_pix'], 
                    codigo_rastreio,
                    dados_proposta.get('data_promessa'),
                    dados_proposta.get('data_expiracao')
                )
            ).start()
        except Exception as e:
            logging.error(f"Falha ao iniciar thread do webhook N8N: {e}")

        return {
            "id": p_id, 
            "numero": protocolo,
            "e_ticket": e_ticket,
            "codigo_rastreio": codigo_rastreio
        }
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def salvar_feedback_recusa(dados):
    db = conectar_bd()
    if not db: return False
    try:
        cursor = db.cursor()
        sql = """INSERT INTO feedbacks_recusa 
                  (sessao_uuid, motivo_texto, cidade_informada, estado_uf, canal_aquisicao, 
                   valor_oferta_recusada, itens_carrinho_json, user_agent, ip_origem, data_recusa) 
                  VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())"""
        
        valores = (
            dados.get('sessao_uuid'),
            dados.get('motivo_texto'),
            dados.get('cidade_informada'),
            dados.get('estado_uf'),
            dados.get('canal_aquisicao'),
            dados.get('valor_oferta_recusada', 0.0),
            dados.get('itens_carrinho_json'),
            dados.get('user_agent'),
            dados.get('ip_origem')
        )
        
        cursor.execute(sql, valores)
        db.commit()
        return True
    except Error as e:
        print(f"ERRO: Falha ao salvar feedback de recusa: {e}")
        return False
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def obter_multiplicador_regiao(cidade, estado_uf):
    db = conectar_bd()
    if not db: return 1.00
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        query = "SELECT multiplicador_preco FROM regioes_atendimento WHERE cidade = %s AND estado_uf = %s AND ativo = 1"
        cursor.execute(query, (cidade, estado_uf))
        res = cursor.fetchone()
        
        if res and res.get('multiplicador_preco') is not None:
            return float(res['multiplicador_preco'])
            
        return 1.00
    except Error as e:
        print(f"ERRO: Falha ao buscar multiplicador de região: {e}")
        return 1.00
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def buscar_produtos_por_categoria(categoria_id):
    db = conectar_bd()
    if not db: return []
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT id, nome_produto, plataforma, foto_oficial_url, valor_pix_base, valor_cred_base FROM catalogo_mestre WHERE categoria_id = %s AND ativo = 1 ORDER BY nome_produto", (categoria_id,))
        return cursor.fetchall()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def buscar_opcoes_pericia(categoria_id):
    db = conectar_bd()
    if not db: return []
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT id, descricao FROM opcoes_estado WHERE categoria_id = %s ORDER BY exibir_ordem, id", (categoria_id,))
        return cursor.fetchall()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def buscar_canais_aquisicao():
    db = conectar_bd()
    if not db: return []
    try:
        cursor = db.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT id, nome_exibicao FROM canais_aquisicao WHERE ativo = 1")
        return cursor.fetchall()
    finally:
        if db and db.is_connected(): cursor.close(); db.close()

def gerar_codigo_rastreio(dados_remetente, numero_protocolo, itens_avaliados):
    ambiente = os.getenv('CORREIOS_AMBIENTE')
    
    if ambiente == "fake":
        logging.info("MODO FAKE ATIVADO: Simulando resposta da API REST dos Correios...")
        codigo_fake = "ET" + str(datetime.datetime.now().strftime('%H%M%S'))
        return codigo_fake, codigo_fake

    empresa = obter_dados_empresa() or {}
    nome_fantasia = empresa.get('nome_fantasia', 'Loja')
    cep_empresa = ''.join(filter(str.isdigit, str(empresa.get('cep', ''))))
    cnpj_empresa = ''.join(filter(str.isdigit, str(empresa.get('cnpj', os.getenv('CORREIOS_CNPJ', '')))))
    cartao_postagem = os.getenv('CORREIOS_CARTAO_POSTAGEM')
    
    cep_cliente = ''.join(filter(str.isdigit, str(dados_remetente.get('cep', ''))))
    cpf_cliente = ''.join(filter(str.isdigit, str(dados_remetente.get('cpf', ''))))

    # --- NOVO: CÁLCULO DINÂMICO DE VALIDADE DA ETIQUETA ---
    try:
        prazo_horas = int(os.getenv('PRAZO_POSTAGEM_HORAS', 72))
        prazo_dias = max(1, prazo_horas // 24)
    except ValueError:
        prazo_dias = 3
        
    # --- ROTEAMENTO PARAMETRIZADO DE CÓDIGOS DE LOGÍSTICA REVERSA ---
    codigo_pac_reverso = os.getenv('CORREIOS_CODIGO_PAC_REVERSO', '03301').strip()
    codigo_sedex_reverso = os.getenv('CORREIOS_CODIGO_SEDEX_REVERSO', '03247').strip()
    
    codigo_servico = codigo_pac_reverso
    if cep_cliente and len(cep_cliente) == 8:
        if int(cep_cliente) < 20000000:
            codigo_servico = codigo_sedex_reverso
            logging.info(f"Roteamento REST: CEP {cep_cliente} classificado como SEDEX Reverso ({codigo_servico})")
        else:
            logging.info(f"Roteamento REST: CEP {cep_cliente} classificado como PAC Reverso ({codigo_servico})")

    peso_total = 0.5
    itens_formatados = []
    
    for item in itens_avaliados:
        qtd = int(item.get('quantidade', 1))
        peso_total += qtd * 0.2
        valor_item = float(item.get('valor_pix_unitario', '0.00'))
        
        itens_formatados.append({
            "conteudo": str(item.get('produto_nome', 'Game Usado'))[:100],
            "quantidade": str(qtd),
            "valor": f"{valor_item:.2f}"
        })

    payload = {
        "codigoServico": codigo_servico,
        "numeroCartaoPostagem": cartao_postagem,
        "observacao": numero_protocolo,
        "logisticaReversa": "S", 
        "embalagem": "N",
        "cienteObjetoNaoProibido": 1,
        "pesoInformado": str(int(peso_total * 1000)),
        "codigoFormatoObjetoInformado": "2", 
        "alturaInformada": "10",
        "larguraInformada": "20",
        "comprimentoInformado": "30",
        
        "remetente": {
            "nome": str(dados_remetente.get('nome', f'Cliente {nome_fantasia}'))[:100],
            "email": str(dados_remetente.get('email', 'contato@mygames.com.br'))[:50], 
            "cpfCnpj": cpf_cliente, 
            "dddCelular": str(dados_remetente.get('telefone', ''))[:2] if len(str(dados_remetente.get('telefone', ''))) > 2 else "11",
            "celular": str(dados_remetente.get('telefone', ''))[2:11] if len(str(dados_remetente.get('telefone', ''))) > 2 else "999999999",
            "endereco": {
                "cep": cep_cliente,
                "logradouro": str(dados_remetente.get('logradouro', ''))[:100],
                "numero": str(dados_remetente.get('numero', ''))[:10],
                "complemento": str(dados_remetente.get('complemento', ''))[:100],
                "bairro": str(dados_remetente.get('bairro', ''))[:100],
                "cidade": str(dados_remetente.get('cidade', ''))[:100],
                "uf": str(dados_remetente.get('uf', ''))[:2]
            }
        },
        
        "destinatario": {
            "nome": nome_fantasia[:100],
            "cpfCnpj": cnpj_empresa,
            "endereco": {
                "cep": cep_empresa,
                "logradouro": str(empresa.get('logradouro', ''))[:100],
                "numero": str(empresa.get('numero', ''))[:10],
                "complemento": str(empresa.get('complemento', ''))[:100],
                "bairro": str(empresa.get('bairro', ''))[:100],
                "cidade": str(empresa.get('cidade', ''))[:100],
                "uf": str(empresa.get('estado_uf', ''))[:2]
            }
        },
        "itensDeclaracaoConteudo": itens_formatados
    }

    token = obter_token_correios() 
    if not token:
        logging.error("Falha ao gerar Token OAuth2 dos Correios.")
        return None, None

    url_api = "https://api.correios.com.br/prepostagem/v1/prepostagens"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    max_tentativas = 2
    for tentativa in range(1, max_tentativas + 1):
        try:
            resp = requests.post(url_api, json=payload, headers=headers, timeout=15)
            
            if resp.status_code in (200, 201):
                dados_resposta = resp.json()
                codigo_rastreio = dados_resposta.get('codigoObjeto')
                e_ticket = dados_resposta.get('eticket', codigo_rastreio)
                
                if codigo_rastreio:
                    logging.info(f"SUCESSO REST! Código de Postagem: {codigo_rastreio}")
                    return e_ticket, codigo_rastreio 
                else:
                    logging.error(f"Sucesso HTTP, mas JSON sem código de rastreio: {resp.text}")
                    return None, None
                    
            elif resp.status_code == 400:
                logging.error(f"Erro 400 - Validação dos Correios: {resp.json().get('msgs', resp.text)}")
                return None, None
            else:
                logging.error(f"Falha na integração REST HTTP {resp.status_code} (tentativa {tentativa}/{max_tentativas}): {resp.text}")

        except Exception as e:
            logging.error(f"Erro de comunicação na API REST dos Correios (tentativa {tentativa}/{max_tentativas}): {e}")

        if tentativa < max_tentativas:
            time.sleep(2)

    return None, None

def enviar_webhook_novo_protocolo(protocolo, cliente, itens_avaliados, total_pix, codigo_rastreio, data_promessa, data_expiracao):
    url_webhook = _limpar_env('N8N_WEBHOOK_URL') or _limpar_env('WEBHOOK_AGENTE_URL_A')
    
    if not url_webhook:
        logging.warning("N8N_WEBHOOK_URL não configurada no .env. Webhook não enviado.")
        return False

    ambiente = _limpar_env('AMBIENTE_EXECUCAO', 'homologacao').lower()
    telefone_limpo = ''.join(filter(str.isdigit, str(cliente.get('whatsapp', ''))))
    if telefone_limpo and len(telefone_limpo) in (10, 11) and not telefone_limpo.startswith('55'):
        telefone_limpo = f"55{telefone_limpo}"
    telefone_override = ''.join(filter(str.isdigit, _limpar_env('PILOTO_TELEFONE_OVERRIDE')))
    
    if telefone_override:
        telefone_limpo = telefone_override
        logging.info(f"Piloto Override Ativo ({ambiente}): Telefone substituído pelo contato autorizado ({telefone_limpo}).")
    elif ambiente == "homologacao":
        telefone_limpo = "5532998522450"
        logging.info(f"Modo Homologação: Telefone substituído pelo contato de teste autorizado ({telefone_limpo}).")
    
    produtos_formatados = []
    for item in itens_avaliados:
        qtd = int(item.get('quantidade', 1))
        valor_un = float(item.get('valor_pix_unitario', 0.0))
        produtos_formatados.append({
            "nome": str(item.get('produto_nome', 'Produto'))[:500],
            "quantidade": qtd,
            "valor_unitario": valor_un,
            "valor_total": valor_un * qtd
        })

    payload = {
        "evento": "novo_protocolo",
        "dados": {
            "protocolo": str(protocolo)[:100],
            "cliente": str(cliente.get('nome_completo', ''))[:200],
            "email": str(cliente.get('email', '')),
            "telefone": telefone_limpo,
            "valor_total_cotacao": float(total_pix),
            "codigo_rastreio": str(codigo_rastreio)[:100] if codigo_rastreio else "",
            "ambiente": ambiente,
            "data_promessa": str(data_promessa) if data_promessa else "",
            "data_expiracao": str(data_expiracao) if data_expiracao else "",
            "produtos": produtos_formatados
        }
    }

    headers = {
        "Content-Type": "application/json"
    }
    
    token_envio = _limpar_env('N8N_BEARER_TOKEN') or _limpar_env('AGENTE_TOKEN_ENVIO')
    if token_envio:
        headers["Authorization"] = f"Bearer {token_envio}"

    intervalos_retentativa = [60, 300, 900, 3600]
    tentativas = 0
    max_tentativas = len(intervalos_retentativa) + 1

    while tentativas < max_tentativas:
        try:
            logging.info(f"Disparando Webhook (Fluxo A). Tentativa {tentativas + 1}/{max_tentativas}. Protocolo: {protocolo}")
            resposta = requests.post(url_webhook, json=payload, headers=headers, timeout=20)
            
            if resposta.status_code == 200:
                try:
                    json_resp = resposta.json()
                    if json_resp.get("ok") is True:
                        logging.info("Webhook (Fluxo A) enviado e aceito com sucesso pelo N8N.")
                        return True
                    else:
                        logging.warning(f"Webhook (Fluxo A) retornou HTTP 200 sem 'ok=true'. Retorno: {resposta.text}")
                except ValueError:
                    logging.warning(f"Webhook (Fluxo A) retornou HTTP 200, mas o corpo não é JSON válido: {resposta.text}")

            elif resposta.status_code in (400, 401, 403, 404, 409):
                logging.error(f"Erro definitivo do cliente ou segurança (HTTP {resposta.status_code}). Retentativas abortadas. Retorno: {resposta.text}")
                return False

            elif resposta.status_code == 429:
                retry_after = resposta.headers.get("Retry-After")
                espera_atual = int(retry_after) if retry_after else intervalos_retentativa[tentativas]
                logging.warning(f"Too Many Requests (HTTP 429). Aguardando {espera_atual}s.")
                if tentativas < len(intervalos_retentativa):
                    time.sleep(espera_atual)
                    tentativas += 1
                    continue
                else:
                    return False

            else:
                logging.warning(f"Falha ao enviar Webhook (Fluxo A). Status: {resposta.status_code}. Retorno: {resposta.text}")

        except requests.exceptions.Timeout:
            logging.error(f"Timeout ao enviar Webhook (Fluxo A) na tentativa {tentativas + 1}.")
        except requests.exceptions.ConnectionError as ce:
            logging.error(f"Erro de conexão ao enviar Webhook (Fluxo A) na tentativa {tentativas + 1}: {ce}")
        except Exception as e:
            logging.error(f"Erro inesperado ao enviar Webhook (Fluxo A) na tentativa {tentativas + 1}: {e}")

        if tentativas < len(intervalos_retentativa):
            tempo_espera = intervalos_retentativa[tentativas]
            logging.info(f"Aguardando {tempo_espera}s para a próxima retentativa...")
            time.sleep(tempo_espera)
        
        tentativas += 1

    logging.error(f"Esgotadas as {max_tentativas} tentativas do Webhook (Fluxo A) para o protocolo {protocolo}. Evento pendente para reconciliação.")
    return False

# ==============================================================================
# --- INTEGRAÇÃO N8N (GATILHO C2: CANCELAMENTO ATIVO) ---
# ==============================================================================
def cancelar_protocolo_por_webhook(protocolo_str, motivo_cancelamento):
    """
    Localiza o protocolo no banco e altera o seu status para "Cancelado".
    Rejeita a alteração se o protocolo já estiver em estado terminal ("Finalizado", "Cancelado", "Expirado" ou "Recusado") ou se não existir.
    O status_id = 21 é o status mapeado para "Cancelado pelo cliente" na tabela status_protocolos.
    """
    db = conectar_bd()
    if not db: return False
    
    try:
        cursor = db.cursor(dictionary=True)
        
        # 1. Verifica se o protocolo existe e se é elegível para cancelamento
        cursor.execute("SELECT id, status, laudo_tecnico FROM protocolos_recompra WHERE numero_protocolo = %s", (protocolo_str,))
        resultado = cursor.fetchone()
        
        if not resultado:
            logging.warning(f"Webhook C2: Protocolo {protocolo_str} não encontrado na base de dados.")
            return False
            
        if resultado['status'] in ('Finalizado', 'Cancelado', 'Expirado', 'Recusado'):
            logging.warning(f"Webhook C2: Recusa ao cancelar {protocolo_str} pois o mesmo encontra-se com status '{resultado['status']}'.")
            return False

        motivo_texto = f"Cancelamento via Agente de WhatsApp. Motivo: {motivo_cancelamento}" if motivo_cancelamento else "Cancelamento via Agente de WhatsApp."
        laudo_atual = (resultado.get('laudo_tecnico') or '').strip()
        novo_laudo = f"{laudo_atual}\n{motivo_texto}".strip() if laudo_atual else motivo_texto

        # 2. Executa o UPDATE (sincroniza o status enum para 'Cancelado', status_id para 21 e grava o motivo)
        sql_update = """UPDATE protocolos_recompra 
                        SET status = 'Cancelado', status_id = 21, laudo_tecnico = %s 
                        WHERE numero_protocolo = %s"""
        cursor.execute(sql_update, (novo_laudo, protocolo_str))

        # 3. Registra o evento na trilha de auditoria atribuído ao usuário de serviço webhooks_n8n
        cursor.execute(
            """INSERT INTO historico_status_protocolo (protocolo_id, status_id, usuario_admin_id, data_alteracao)
               VALUES (%s, 21, COALESCE((SELECT id FROM usuarios_admin WHERE usuario_login = 'webhooks_n8n' LIMIT 1), (SELECT id FROM usuarios_admin ORDER BY id ASC LIMIT 1)), NOW())""",
            (resultado['id'],)
        )
        db.commit()
        
        logging.info(f"Webhook C2: Protocolo {protocolo_str} cancelado com sucesso. Motivo: {motivo_cancelamento}")
        
        return True
        
    except Error as e:
        logging.error(f"Erro no banco de dados ao tentar cancelar o protocolo {protocolo_str}: {e}")
        return False
    finally:
        if db and db.is_connected():
            cursor.close()
            db.close()

# ==============================================================================
# --- INTEGRAÇÃO N8N (REPESCAGEM: REAGENDAMENTO DE POSTAGEM) ---
# ==============================================================================
def reagendar_protocolo_por_webhook(protocolo_str, nova_data_str):
    """
    Atualiza o protocolo para status_id = 24 (Reagendado - Aguardando postagem),
    validando que nova_data_str (DD/MM/AAAA) seja igual ou posterior à data atual (America/Sao_Paulo).
    Grava a tag estruturada [REAGENDADO_ATE: AAAA-MM-DD] no laudo_tecnico e registra histórico.
    """
    try:
        dt_nova = datetime.datetime.strptime(str(nova_data_str).strip(), "%d/%m/%Y").date()
        hoje_sp = datetime.datetime.now(ZoneInfo("America/Sao_Paulo")).date()
        if dt_nova < hoje_sp:
            return {"sucesso": False, "codigo_http": 400, "detalhe": "Data inválida ou anterior à data atual"}
    except (ValueError, TypeError):
        return {"sucesso": False, "codigo_http": 400, "detalhe": "Data inválida ou anterior à data atual"}

    db = conectar_bd()
    if not db:
        return {"sucesso": False, "codigo_http": 500, "detalhe": "Erro interno de conexão com banco de dados"}

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, status, status_id, laudo_tecnico FROM protocolos_recompra WHERE numero_protocolo = %s",
            (protocolo_str,)
        )
        resultado = cursor.fetchone()

        if not resultado:
            logging.warning(f"Webhook Reagendar: Protocolo {protocolo_str} não encontrado.")
            return {"sucesso": False, "codigo_http": 404, "detalhe": "Protocolo não encontrado"}

        if resultado['status'] in ('Finalizado', 'Cancelado', 'Expirado', 'Recusado'):
            logging.warning(f"Webhook Reagendar: Conflito para {protocolo_str} com status '{resultado['status']}'.")
            return {"sucesso": False, "codigo_http": 409, "status_atual": resultado['status']}

        if resultado.get('status_id') not in (1, 23, 24, 25):
            logging.warning(f"Webhook Reagendar: Protocolo {protocolo_str} já avançou na esteira (status_id={resultado.get('status_id')}).")
            return {"sucesso": False, "codigo_http": 409, "status_atual": "Postado/Em Análise"}

        data_iso = dt_nova.strftime("%Y-%m-%d")
        data_br = dt_nova.strftime("%d/%m/%Y")
        tag_reagendamento = f"[REAGENDADO_ATE: {data_iso}]"

        laudo_atual = (resultado.get('laudo_tecnico') or '').strip()
        laudo_limpo = re.sub(r'\[REAGENDADO_ATE:\s*\d{4}-\d{2}-\d{2}\]', '', laudo_atual).strip()
        nota_log = f"{tag_reagendamento} Postagem reagendada via Agente WhatsApp para {data_br}."
        novo_laudo = f"{laudo_limpo}\n{nota_log}".strip() if laudo_limpo else nota_log

        cursor.execute(
            "UPDATE protocolos_recompra SET status_id = 24, laudo_tecnico = %s WHERE id = %s",
            (novo_laudo, resultado['id'])
        )
        cursor.execute(
            """INSERT INTO historico_status_protocolo (protocolo_id, status_id, usuario_admin_id, data_alteracao)
               VALUES (%s, 24, COALESCE((SELECT id FROM usuarios_admin WHERE usuario_login = 'webhooks_n8n' LIMIT 1), (SELECT id FROM usuarios_admin ORDER BY id ASC LIMIT 1)), NOW())""",
            (resultado['id'],)
        )
        db.commit()

        logging.info(f"Webhook Reagendar: Protocolo {protocolo_str} reagendado até {data_br} (status_id=24).")
        return {"sucesso": True, "codigo_http": 200, "nova_data_prevista": data_br}

    except Error as e:
        logging.error(f"Erro no banco de dados ao reagendar protocolo {protocolo_str}: {e}")
        return {"sucesso": False, "codigo_http": 500, "detalhe": "Erro interno ao atualizar banco de dados"}
    finally:
        if db and db.is_connected():
            cursor.close()
            db.close()

# ==============================================================================
# --- INTEGRAÇÃO N8N (REPESCAGEM: FALTA DE CONTATO / CARÊNCIA) ---
# ==============================================================================
def registrar_falta_contato_por_webhook(protocolo_str):
    """
    Atualiza o protocolo para status_id = 25 (Aguardando postagem (Carência)),
    registrando a data/hora na tabela historico_status_protocolo para contagem dos dias de carência.
    """
    try:
        dias_carencia = int(_limpar_env('PRAZO_CARENCIA_EXPIRACAO_DIAS', '10'))
    except ValueError:
        dias_carencia = 10

    db = conectar_bd()
    if not db:
        return {"sucesso": False, "codigo_http": 500, "detalhe": "Erro interno de conexão com banco de dados"}

    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, status, status_id, laudo_tecnico FROM protocolos_recompra WHERE numero_protocolo = %s",
            (protocolo_str,)
        )
        resultado = cursor.fetchone()

        if not resultado:
            logging.warning(f"Webhook Falta Contato: Protocolo {protocolo_str} não encontrado.")
            return {"sucesso": False, "codigo_http": 404, "detalhe": "Protocolo não encontrado"}

        if resultado['status'] in ('Finalizado', 'Cancelado', 'Expirado', 'Recusado'):
            logging.warning(f"Webhook Falta Contato: Conflito para {protocolo_str} com status '{resultado['status']}'.")
            return {"sucesso": False, "codigo_http": 409, "status_atual": resultado['status']}

        if resultado.get('status_id') not in (1, 23, 24, 25):
            logging.warning(f"Webhook Falta Contato: Protocolo {protocolo_str} já avançou na esteira (status_id={resultado.get('status_id')}).")
            return {"sucesso": False, "codigo_http": 409, "status_atual": "Postado/Em Análise"}

        laudo_atual = (resultado.get('laudo_tecnico') or '').strip()
        nota_log = f"Falta de contato após 3 tentativas (Agente WhatsApp). Iniciada carência de {dias_carencia} dias corridos."
        novo_laudo = f"{laudo_atual}\n{nota_log}".strip() if laudo_atual else nota_log

        cursor.execute(
            "UPDATE protocolos_recompra SET status_id = 25, laudo_tecnico = %s WHERE id = %s",
            (novo_laudo, resultado['id'])
        )
        cursor.execute(
            """INSERT INTO historico_status_protocolo (protocolo_id, status_id, usuario_admin_id, data_alteracao)
               VALUES (%s, 25, COALESCE((SELECT id FROM usuarios_admin WHERE usuario_login = 'webhooks_n8n' LIMIT 1), (SELECT id FROM usuarios_admin ORDER BY id ASC LIMIT 1)), NOW())""",
            (resultado['id'],)
        )
        db.commit()

        logging.info(f"Webhook Falta Contato: Protocolo {protocolo_str} movido para carência de {dias_carencia} dias (status_id=25).")
        return {"sucesso": True, "codigo_http": 200, "dias_carencia": dias_carencia}

    except Error as e:
        logging.error(f"Erro no banco de dados ao registrar falta de contato do protocolo {protocolo_str}: {e}")
        return {"sucesso": False, "codigo_http": 500, "detalhe": "Erro interno ao atualizar banco de dados"}
    finally:
        if db and db.is_connected():
            cursor.close()
            db.close()