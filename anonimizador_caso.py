#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================================
 ANONIMIZADOR CASO  -  Etapa "A" (Anonimizacao) do Metodo CASO
============================================================================
 O que ele faz:
   1. Le todos os arquivos de texto de uma pasta de ENTRADA
      (.txt, .csv, .md, .log  -> historico de WhatsApp, contratos, etc.)
   2. Encontra dados sensiveis via REGEX (CPF, CNPJ, e-mail, telefone, CEP)
      e nomes de clientes que voce listar.
   3. Substitui cada dado por um CODIGO consistente
      (o mesmo valor vira sempre o mesmo codigo).
   4. Salva copias JA ANONIMIZADAS na pasta de SAIDA  -> ESSAS voce sobe na IA.
   5. Gera um GLOSSARIO (glossario_caso.csv e .json) que diz qual codigo
      significa qual cliente/dado.  -> ISSO FICA SO NO SEU COMPUTADOR.

 REGRA DE OURO (LGPD / sigilo):
   - Suba na IA APENAS os arquivos da pasta de saida.
   - NUNCA suba o glossario. Ele e a "chave" que reidentifica tudo.

 Como usar (exemplos):
   python anonimizador_caso.py --demo          # cria dados de exemplo e roda
   python anonimizador_caso.py                 # usa as pastas padrao abaixo
   python anonimizador_caso.py -e ./entrada -s ./saida -c ./clientes.txt

 Dependencias: nenhuma. So a biblioteca padrao do Python 3.8+.
============================================================================
"""

import argparse
import csv
import json
import os
import re
import sys
from pathlib import Path

# --------------------------------------------------------------------------
# CONFIGURACAO PADRAO (pode sobrescrever pela linha de comando)
# --------------------------------------------------------------------------
PASTA_ENTRADA_PADRAO = "entrada"     # onde estao os arquivos originais
PASTA_SAIDA_PADRAO   = "saida"       # onde saem os arquivos anonimizados
ARQ_CLIENTES_PADRAO  = "clientes.txt"  # 1 nome de cliente por linha (opcional)
EXTENSOES = {".txt", ".csv", ".md", ".log"}

# --------------------------------------------------------------------------
# PADROES REGEX  (a ordem importa: do mais especifico para o mais generico)
# --------------------------------------------------------------------------
# CNPJ tem 14 digitos -> processar ANTES do CPF para nao ser cortado.
PADROES = [
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")),
    ("CNPJ",  re.compile(r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b")),
    ("CPF",   re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")),
    # Telefone BR: com ou sem +55, com ou sem DDD entre parenteses, 8 ou 9 digitos
    ("TEL",   re.compile(r"(?:\+?55\s?)?\(?\d{2}\)?[\s.\-]?9?\d{4}[\s.\-]?\d{4}\b")),
    ("CEP",   re.compile(r"\b\d{5}-?\d{3}\b")),
]

PREFIXO = {
    "EMAIL": "EMAIL",
    "CNPJ":  "CNPJ",
    "CPF":   "CPF",
    "TEL":   "TELEFONE",
    "CEP":   "CEP",
    "CLIENTE": "CLIENTE",
}


class Anonimizador:
    """Mantem um mapa consistente valor_original -> codigo, por tipo."""

    def __init__(self):
        # mapa[tipo][valor_original] = codigo
        self.mapa = {}
        # contador por tipo
        self.contador = {}

    def _codigo(self, tipo, valor):
        valor_norm = valor.strip()
        self.mapa.setdefault(tipo, {})
        if valor_norm in self.mapa[tipo]:
            return self.mapa[tipo][valor_norm]
        self.contador[tipo] = self.contador.get(tipo, 0) + 1
        codigo = f"[{PREFIXO[tipo]}_{self.contador[tipo]:03d}]"
        self.mapa[tipo][valor_norm] = codigo
        return codigo

    def anonimizar_texto(self, texto, nomes_clientes):
        """Aplica primeiro os nomes de clientes, depois os padroes regex."""
        # 1) Nomes de clientes (do mais longo p/ o mais curto, sem diferenciar acento/caixa)
        for nome in sorted(nomes_clientes, key=len, reverse=True):
            if not nome.strip():
                continue
            codigo = self._codigo("CLIENTE", nome)
            # \b nas bordas; re.IGNORECASE p/ pegar variacoes de caixa
            padrao = re.compile(r"\b" + re.escape(nome.strip()) + r"\b", re.IGNORECASE)
            texto = padrao.sub(codigo, texto)

        # 2) Padroes estruturados (email, CNPJ, CPF, telefone, CEP)
        for tipo, regex in PADROES:
            def _repl(m, _tipo=tipo):
                return self._codigo(_tipo, m.group(0))
            texto = regex.sub(_repl, texto)

        return texto

    def glossario_linhas(self):
        """Retorna lista de dicts: codigo, tipo, valor_original."""
        linhas = []
        for tipo, valores in self.mapa.items():
            for valor, codigo in valores.items():
                linhas.append({
                    "codigo": codigo,
                    "tipo": tipo,
                    "valor_original": valor,
                })
        # ordena por tipo e codigo para ficar legivel
        linhas.sort(key=lambda x: (x["tipo"], x["codigo"]))
        return linhas


def carregar_nomes(arq_clientes):
    p = Path(arq_clientes)
    if not p.exists():
        return []
    nomes = []
    for linha in p.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#"):
            nomes.append(linha)
    return nomes


def processar(pasta_entrada, pasta_saida, arq_clientes):
    entrada = Path(pasta_entrada)
    saida = Path(pasta_saida)
    if not entrada.exists():
        print(f"[ERRO] Pasta de entrada nao encontrada: {entrada.resolve()}")
        sys.exit(1)
    saida.mkdir(parents=True, exist_ok=True)

    nomes = carregar_nomes(arq_clientes)
    anon = Anonimizador()

    arquivos = [f for f in entrada.rglob("*") if f.is_file() and f.suffix.lower() in EXTENSOES]
    if not arquivos:
        print(f"[AVISO] Nenhum arquivo {sorted(EXTENSOES)} em {entrada.resolve()}")

    for f in arquivos:
        texto = f.read_text(encoding="utf-8", errors="replace")
        texto_anon = anon.anonimizar_texto(texto, nomes)
        destino = saida / f.relative_to(entrada)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto_anon, encoding="utf-8")
        print(f"  anonimizado: {f.name}  ->  {destino}")

    # ------- Glossario (fica LOCAL, NUNCA sobe na IA) -------
    linhas = anon.glossario_linhas()
    glos_csv = Path(pasta_saida).parent / "glossario_caso.csv"
    glos_json = Path(pasta_saida).parent / "glossario_caso.json"

    with open(glos_csv, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.DictWriter(fp, fieldnames=["codigo", "tipo", "valor_original"])
        w.writeheader()
        w.writerows(linhas)

    with open(glos_json, "w", encoding="utf-8") as fp:
        json.dump(linhas, fp, ensure_ascii=False, indent=2)

    # ------- Resumo -------
    print("\n" + "=" * 60)
    print("RESUMO DA ANONIMIZACAO")
    print("=" * 60)
    print(f"Arquivos processados : {len(arquivos)}")
    for tipo in sorted(anon.contador):
        print(f"  {tipo:8s}: {anon.contador[tipo]} ocorrencia(s) unica(s)")
    print(f"\nArquivos anonimizados em : {saida.resolve()}   <- SUBA ESTES NA IA")
    print(f"Glossario (chave) em     : {glos_csv.resolve()}")
    print(f"                           {glos_json.resolve()}")
    print("\n>> NUNCA envie o glossario para a IA. Ele reidentifica os dados. <<")


def criar_demo(pasta_entrada, arq_clientes):
    """Gera arquivos de exemplo para testar o script."""
    entrada = Path(pasta_entrada)
    entrada.mkdir(parents=True, exist_ok=True)

    Path(arq_clientes).write_text(
        "# Um nome de cliente por linha (razao social ou nome fantasia)\n"
        "Padaria Pao Quente\n"
        "Studio Bella Estetica\n"
        "TransLog Transportes\n",
        encoding="utf-8",
    )

    (entrada / "whatsapp_padaria.txt").write_text(
        "Conversa com Padaria Pao Quente\n"
        "Cliente: Bom dia! Aqui e o Joao da Padaria Pao Quente, CNPJ 12.345.678/0001-90.\n"
        "Contador: Bom dia! Pode me mandar no meu email contato@escritorio.com.br?\n"
        "Cliente: Claro. Meu CPF e 123.456.789-00 e meu whats e (11) 98888-7777.\n"
        "Cliente: Acabei de contratar 2 funcionarios, preciso de ajuda com folha.\n",
        encoding="utf-8",
    )
    (entrada / "contrato_studio.csv").write_text(
        "cliente,servico,vigencia,cep,telefone\n"
        "Studio Bella Estetica,Simples Nacional,2025-12-31,04567-000,(11) 3222-1010\n"
        "TransLog Transportes,Lucro Presumido,2026-06-30,88010-100,+55 47 99999-1234\n",
        encoding="utf-8",
    )
    print(f"[DEMO] Exemplos criados em {entrada.resolve()} e {Path(arq_clientes).resolve()}\n")


def main():
    ap = argparse.ArgumentParser(description="Anonimizador CASO - anonimiza dados de clientes via regex e gera glossario local.")
    ap.add_argument("-e", "--entrada", default=PASTA_ENTRADA_PADRAO, help="pasta com os arquivos originais")
    ap.add_argument("-s", "--saida", default=PASTA_SAIDA_PADRAO, help="pasta onde salvar os arquivos anonimizados")
    ap.add_argument("-c", "--clientes", default=ARQ_CLIENTES_PADRAO, help="arquivo .txt com nomes de clientes (1 por linha)")
    ap.add_argument("--demo", action="store_true", help="cria arquivos de exemplo e roda a anonimizacao")
    args = ap.parse_args()

    if args.demo:
        criar_demo(args.entrada, args.clientes)

    processar(args.entrada, args.saida, args.clientes)


if __name__ == "__main__":
    main()
