# Phantom GSM v2.0 — Sistema de Privacidade Remota

Sistema profissional de painel de privacidade para manutenção remota via UltraViewer/AnyDesk.

## 🎯 Características

✅ **Bloqueio Visual Apenas** - A tela do cliente fica bloqueada, mas sua sessão remota continua visível
✅ **Sem Interferência na Sessão Remota** - Você consegue controlar o PC normalmente
✅ **Suporte a Mídia** - Imagens, GIFs e Vídeos
✅ **Identificação Automática** de Clientes
✅ **Autenticação Segura** - Credenciais SHA-256

## 📦 Componentes

| Arquivo | Descrição |
|---|---|
| `Painel_GMS.exe` | Painel do técnico — controla o bloqueio |
| `Cliente_GMS.exe` | Aplicação do cliente — exibe a tela bloqueada |
| `compilar.bat` | Script de compilação automática |

## 🚀 Como Compilar

### Pré-requisitos
- Windows 7+ (64-bit)
- Python 3.11+ instalado e no PATH

### Compilação Automática (recomendada)
1. Clique 2x em `compilar.bat`
2. Aguarde a instalação das dependências e compilação
3. Os EXEs serão gerados na pasta `dist\`

## 🔐 Credenciais Padrão

| Campo | Valor |
|---|---|
| Usuário | `phantom` |
| Senha | `Alice2026` |

## 📡 Configuração de IP (Rede)

Por padrão, o sistema funciona em `localhost` (127.0.0.1) - mesma máquina.

Para usar **Painel e Cliente em PCs diferentes**:

1. Edite `src/painel.py` e altere:
   ```python
   SERVER_IP = "192.168.1.100"  # Altere para o IP do seu PC
   ```

2. Edite `src/cliente.py` e altere:
   ```python
   SERVER_IP = "192.168.1.100"  # IP do PC onde o Painel está
   ```

## 🎮 Como Usar

### No PC do Técnico (Painel_GMS.exe)
1. Execute `Painel_GMS.exe`
2. Login com as credenciais acima
3. Use os botões para controlar

### No PC do Cliente (Cliente_GMS.exe)
1. Execute `Cliente_GMS.exe`
2. A aplicação vai se conectar ao painel automaticamente

## 🔒 Segurança

- ✅ Alt+Tab bloqueado
- ✅ ESC bloqueado
- ✅ Alt+F4 bloqueado
- ✅ Windows Key bloqueado
- ✅ Sessão remota totalmente funcional

---

© 2026 Phantom GSM — Versão 2.0