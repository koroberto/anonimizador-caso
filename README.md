# 🔐 Anonimizador CASO

> Anonimize os dados dos seus clientes **antes** de enviá-los para uma IA (ChatGPT, Claude, Gemini, etc.).
> Roda **100% no seu navegador** — nenhum dado sai da sua máquina.

Ferramenta simples e sem dependências para trocar **CPF, CNPJ, e-mail, telefone, CEP e nomes de clientes** por códigos, gerando um **glossário** que permite reverter tudo depois — só no seu computador.

Faz parte da etapa **A** do **Método CASO**, uma forma prática de o escritório contábil usar IA para vender mais para a base de clientes que já tem.

---

## ✨ Por que isso existe

Usar IA para analisar sua carteira de clientes é poderoso — mas jogar dados sensíveis (CPF, CNPJ, conversas de WhatsApp) numa ferramenta pública é um risco de **sigilo e LGPD**.

A solução é simples: **anonimizar antes de enviar.** A IA analisa `[CLIENTE_001]` do mesmo jeito que analisaria "Padaria do João" — e você continua sabendo quem é cada um, porque o glossário fica com você.

---

## 🧭 O Método CASO

| Letra | Etapa | O que fazer |
|-------|-------|-------------|
| **C** | Contexto | Reúna tudo sobre o cliente: histórico, serviços contratados, vigência, porte, regime. |
| **A** | **Anonimização** | 👈 *É o que esta ferramenta faz.* Troque os dados sensíveis por códigos. |
| **S** | Solicitação | Dê a instrução certa à IA: "qual o próximo serviço ideal para cada cliente e por quê?". |
| **O** | Oferta | Monte a proposta irresistível, ancorada no momento real do cliente. |

---

## 🚀 Como usar

### Opção 1 — Abrir direto no navegador
Baixe o repositório e dê **dois cliques** em `index.html`. Pronto. Funciona até offline (pode desligar a internet e testar).

### Opção 2 — Publicar no GitHub Pages
1. Suba estes arquivos para um repositório público.
2. Vá em **Settings → Pages**.
3. Em *Source*, escolha a branch `main` e a pasta `/root`.
4. Acesse o link gerado. O `index.html` é servido automaticamente.

### Passo a passo dentro da ferramenta
1. **Cole um texto** e/ou **arraste arquivos** (`.txt`, `.csv`, `.md`, `.log`).
2. Liste os **nomes dos clientes** (um por linha).
3. Clique em **Anonimizar**.
4. Baixe os **arquivos anonimizados** (vários viram um `.zip`) → **estes você envia para a IA**.
5. Baixe o **glossário** (`.csv` / `.json`) → **este fica só com você**.

> 💡 Botão **"Carregar exemplo"** preenche dados fictícios para você testar na hora.

---

## 🔎 O que é detectado

| Tipo | Como | Vira |
|------|------|------|
| E-mail | regex | `[EMAIL_001]` |
| CNPJ | regex | `[CNPJ_001]` |
| CPF | regex | `[CPF_001]` |
| Telefone (com/sem +55 e DDD) | regex | `[TELEFONE_001]` |
| CEP | regex | `[CEP_001]` |
| Nomes de clientes | lista que você fornece | `[CLIENTE_001]` |

O **mesmo valor sempre recebe o mesmo código** — inclusive entre arquivos diferentes — então a IA ainda consegue cruzar as informações de cada cliente.

---

## ⚠️ Limitações (leia antes de confiar 100%)

- A detecção é por **expressões regulares (regex)**, não por IA. **Revise a saída** antes de enviar.
- **Primeiros nomes soltos** (ex.: "o João" no meio de uma conversa) só são trocados se estiverem na lista de nomes.
- **Valores em R$ e datas são preservados de propósito** — a IA precisa deles para analisar o momento do cliente.

---

## 🚨 Regra de ouro

**Nunca envie o glossário para a IA.** Ele é a chave que reidentifica todos os dados. Envie apenas os arquivos anonimizados.

---

## 💻 Versão linha de comando (opcional)

Para quem prefere rodar em lote, o repositório inclui `anonimizador_caso.py` (Python 3.8+, sem dependências):

```bash
python anonimizador_caso.py --demo          # cria exemplos e roda
python anonimizador_caso.py                 # usa as pastas padrão
python anonimizador_caso.py -e ./entrada -s ./saida -c ./clientes.txt
```

---

## 🗂️ Estrutura do projeto

```
.
├── index.html              # a ferramenta (abra no navegador)
├── anonimizador_caso.py    # versão linha de comando (opcional)
├── README.md
└── LICENSE
```

---

## 📄 Licença

Distribuído sob a licença MIT. Veja [LICENSE](LICENSE).

---

*Feito para ajudar escritórios contábeis a usar IA com segurança.*
