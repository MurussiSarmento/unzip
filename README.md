# 📦 Batch ZIP Extractor

Uma aplicação GUI moderna e robusta para extração em lote de arquivos ZIP com interface intuitiva e funcionalidades avançadas de gerenciamento de conflitos.

![Python](https://img.shields.io/badge/Python-3.6+-blue.svg)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Stable-brightgreen.svg)

## 🌟 Características Principais

### ✨ **Interface Moderna**
- Interface gráfica intuitiva construída com Tkinter
- Design responsivo com barra de progresso em tempo real
- Sistema de logs detalhado com diferentes níveis de informação
- Botões de controle para pausar, cancelar e gerenciar operações

### 🚀 **Funcionalidades Avançadas**
- **Extração em Lote**: Selecione múltiplos arquivos ZIP para extração simultânea
- **Extração Direta**: Todos os conteúdos são extraídos diretamente na pasta de destino
- **Resolução de Conflitos**: Sistema inteligente para lidar com arquivos duplicados
- **Caminhos Longos**: Detecção e resolução automática de limitações do Windows
- **Multi-threading**: Processamento assíncrono para manter a interface responsiva
- **Cancelamento Seguro**: Interrompa operações a qualquer momento sem corromper dados

### 🛡️ **Gerenciamento de Conflitos**
- **Overwrite**: Substitui arquivos existentes
- **Skip**: Mantém arquivos existentes e pula novos
- **Rename**: Cria nomes únicos para evitar conflitos
- **Apply to All**: Aplica a mesma decisão para todos os conflitos futuros

### 📏 **Tratamento de Caminhos Longos**
- Detecção automática de caminhos que excedem 260 caracteres (limite do Windows)
- Diálogo interativo para renomeação manual
- Opção de renomeação automática para todos os casos
- Preservação da estrutura de diretórios quando possível

## 📋 Requisitos do Sistema

### **Requisitos Mínimos**
- **Sistema Operacional**: Windows 7/8/10/11
- **Python**: 3.6 ou superior
- **RAM**: 512 MB (mínimo), 1 GB (recomendado)
- **Espaço em Disco**: 50 MB para a aplicação + espaço para arquivos extraídos

### **Dependências Python**
```
tkinter (incluído no Python padrão)
zipfile (biblioteca padrão)
os (biblioteca padrão)
shutil (biblioteca padrão)
pathlib (biblioteca padrão)
threading (biblioteca padrão)
queue (biblioteca padrão)
time (biblioteca padrão)
datetime (biblioteca padrão)
```

## 🚀 Instalação e Configuração

### **Método 1: Instalação Rápida**
```bash
# Clone ou baixe o repositório
git clone <repository-url>
cd batch-zip-extractor

# Execute a aplicação
python zip_extractor_gui.py
```

### **Método 2: Instalação com Ambiente Virtual**
```bash
# Crie um ambiente virtual
python -m venv venv

# Ative o ambiente virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Execute a aplicação
python zip_extractor_gui.py
```

### **Método 3: Executável Standalone**
```bash
# Instale PyInstaller
pip install pyinstaller

# Crie executável
pyinstaller --onefile --windowed zip_extractor_gui.py

# O executável estará em dist/zip_extractor_gui.exe
```

## 📖 Guia de Uso Completo

### **1. Iniciando a Aplicação**
1. Execute `python zip_extractor_gui.py`
2. A interface principal será exibida
3. Verifique se todos os componentes estão visíveis

### **2. Selecionando Arquivos ZIP**
```
1. Clique em "Select ZIP Files"
2. Use Ctrl+Click para seleção múltipla
3. Arquivos selecionados aparecerão na lista
4. Use "Clear All" para limpar a seleção
```

### **3. Escolhendo Destino**
```
1. Clique em "Select Destination Folder"
2. Navegue até a pasta desejada
3. Confirme a seleção
4. O caminho aparecerá no campo de destino
```

### **4. Iniciando Extração**
```
1. Clique em "Start Extraction"
2. Acompanhe o progresso na barra
3. Monitore logs na seção inferior
4. Responda diálogos quando necessário
```

### **5. Gerenciando Conflitos**
Quando um arquivo já existe:
```
┌─ File Conflict Dialog ─────────────────┐
│ File already exists:                   │
│ C:\dest\folder\document.txt            │
│                                        │
│ How would you like to resolve?         │
│ ○ Overwrite - Replace existing file    │
│ ● Skip - Keep existing file            │
│ ○ Rename - Keep both files             │
│                                        │
│ ☑ Apply to all future conflicts       │
│                                        │
│ [OK] [Cancel Extraction]               │
└────────────────────────────────────────┘
```

### **6. Tratando Caminhos Longos**
Quando detectado caminho > 260 caracteres:
```
┌─ Long Path Detected ───────────────────┐
│ Path too long for Windows:             │
│ Very\Long\Path\To\File\With\Many\...   │
│                                        │
│ Enter a shorter name:                  │
│ [Shortened_File_Name.txt            ]  │
│                                        │
│ ☑ Apply to all subsequent long paths   │
│                                        │
│ [OK] [Cancel]                          │
└────────────────────────────────────────┘
```

## 🔧 Funcionalidades Técnicas

### **Arquitetura Multi-threaded**
```
Main Thread (GUI)
├── UI Updates
├── Event Handling
├── Dialog Management
└── Queue Processing

Worker Thread (Extraction)
├── ZIP Processing
├── File Operations
├── Progress Reporting
└── Error Handling

Communication Queues
├── progress_queue: Atualizações de progresso
├── log_queue: Mensagens de log
├── dialog_queue: Solicitações de diálogo
└── response_queue: Respostas do usuário
```

### **Sistema de Logs**
```
[15:30:45] [INFO]    Iniciando extração de 3 arquivos ZIP
[15:30:46] [INFO]    ✓ Processando: projeto1.zip
[15:30:47] [WARNING] Caminho longo detectado: arquivo_com_nome_muito_longo.txt
[15:30:48] [INFO]    ✓ Auto-renomeado: arquivo_com_nome_muito_longo.txt -> arquivo_curto.txt
[15:30:49] [WARNING] Conflito detectado: documento.pdf já existe
[15:30:50] [INFO]    ✓ Renomeando para: documento (1).pdf
[15:30:51] [SUCCESS] Extração concluída: 45 arquivos extraídos
```

### **Estrutura de Saída**
```
Destination_Folder/
├── arquivo1.txt                    # Do primeiro ZIP
├── arquivo2.pdf                    # Do segundo ZIP
├── documento.docx                  # Original
├── documento (1).docx              # Renomeado automaticamente
├── imagem.jpg                      # Do terceiro ZIP
└── pasta_extraida/                 # Estrutura preservada
    ├── subpasta/
    │   └── arquivo_interno.txt
    └── outro_arquivo.dat
```

## ⚙️ Configurações Avançadas

### **Personalização de Comportamento**
```python
# No código, você pode ajustar:
MAX_PATH_LENGTH = 260           # Limite de caminho do Windows
AUTO_RENAME_PATTERN = "{name} ({counter}){ext}"  # Padrão de renomeação
LOG_LEVELS = ["INFO", "WARNING", "ERROR", "SUCCESS"]  # Níveis de log
PROGRESS_UPDATE_INTERVAL = 0.1  # Intervalo de atualização (segundos)
```

### **Otimização de Performance**
```python
# Para arquivos grandes:
- Use SSD para melhor performance
- Mantenha espaço livre suficiente (2x o tamanho dos ZIPs)
- Feche outros programas pesados durante extração
- Use modo "Apply to All" para reduzir interrupções
```

## 🐛 Troubleshooting

### **Problemas Comuns e Soluções**

#### **1. Aplicação não inicia**
```
Problema: ModuleNotFoundError: No module named 'tkinter'
Solução: 
  - Windows: Reinstale Python com "tcl/tk and IDLE" marcado
  - Linux: sudo apt-get install python3-tk
  - Mac: brew install python-tk
```

#### **2. Erro de permissão**
```
Problema: PermissionError: [Errno 13] Permission denied
Solução:
  - Execute como administrador
  - Verifique permissões da pasta de destino
  - Escolha pasta diferente (ex: Desktop)
```

#### **3. Caminhos muito longos**
```
Problema: OSError: [Errno 36] File name too long
Solução:
  - Use a funcionalidade de renomeação automática
  - Escolha pasta de destino com caminho mais curto
  - Ative "Apply to all" para caminhos longos
```

#### **4. Arquivos corrompidos**
```
Problema: BadZipFile: File is not a zip file
Solução:
  - Verifique se o arquivo não está corrompido
  - Tente abrir o ZIP em outro programa
  - Re-baixe o arquivo se necessário
```

#### **5. Interface travada**
```
Problema: Interface não responde durante extração
Solução:
  - Aguarde - processamento em background
  - Use "Cancel" se necessário
  - Reinicie a aplicação em último caso
```

### **Logs de Debug**
```python
# Para debug avançado, adicione no início do arquivo:
import logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(levelname)s - %(message)s')
```

## 📊 Limitações Conhecidas

### **Limitações Técnicas**
- **Tamanho máximo**: Limitado pelo espaço em disco disponível
- **Número de arquivos**: Testado até 10.000 arquivos por ZIP
- **Tipos de arquivo**: Suporta apenas arquivos ZIP padrão
- **Compressão**: Não suporta ZIPs com senha ou criptografia avançada

### **Limitações de Sistema**
- **Windows**: Limitação de 260 caracteres para caminhos (contornada)
- **Memória**: Uso de RAM proporcional ao número de arquivos
- **CPU**: Performance dependente da velocidade do processador

## 🔒 Segurança

### **Práticas de Segurança Implementadas**
- ✅ Validação de caminhos para prevenir directory traversal
- ✅ Verificação de tipos de arquivo
- ✅ Tratamento seguro de exceções
- ✅ Limpeza automática de recursos
- ✅ Não execução de arquivos extraídos

### **Recomendações de Uso Seguro**
- 🔍 Sempre verifique a origem dos arquivos ZIP
- 🛡️ Use antivírus atualizado
- 📁 Extraia em pastas isoladas primeiro
- 🔒 Não execute arquivos .exe extraídos sem verificação

## 🧪 Testes

### **Arquivos de Teste Incluídos**
O projeto inclui um script para gerar arquivos de teste:

```bash
python create_test_zips.py
```

Isto criará:
- `config_backup.zip` - Arquivo simples com configurações
- `projeto1.zip` - Projeto com estrutura de pastas
- `projeto2.zip` - Projeto com arquivos diversos
- `projeto_com_nomes_longos.zip` - Teste de caminhos longos

### **Cenários de Teste**
```
✅ Extração de arquivo único
✅ Extração em lote (múltiplos ZIPs)
✅ Conflitos de nomes de arquivo
✅ Caminhos longos (>260 caracteres)
✅ Estruturas de pastas complexas
✅ Arquivos com caracteres especiais
✅ Cancelamento durante extração
✅ Tratamento de erros
```

## 🤝 Contribuição

### **Como Contribuir**
1. **Fork** o repositório
2. **Crie** uma branch para sua feature (`git checkout -b feature/nova-funcionalidade`)
3. **Commit** suas mudanças (`git commit -am 'Adiciona nova funcionalidade'`)
4. **Push** para a branch (`git push origin feature/nova-funcionalidade`)
5. **Abra** um Pull Request

### **Diretrizes de Contribuição**
- 📝 Mantenha o código bem documentado
- 🧪 Adicione testes para novas funcionalidades
- 🎨 Siga o estilo de código existente
- 📋 Atualize a documentação quando necessário

## 📝 Changelog

### **v2.1.0** (Atual)
- ✨ Adicionado sistema de resolução de conflitos
- 🔧 Corrigido problema com diálogos não aparecendo
- 📊 Melhorado sistema de logs com cores
- 🚀 Otimizada comunicação entre threads

### **v2.0.0**
- 🎯 Mudança para extração direta (sem subpastas)
- ⚡ Implementado sistema de filas thread-safe
- 🎨 Interface redesenhada com melhor UX
- 📏 Adicionado tratamento de caminhos longos

### **v1.0.0**
- 🎉 Versão inicial
- 📦 Extração básica em lote
- 🖥️ Interface GUI com Tkinter
- 📊 Barra de progresso simples

## 📄 Licença

```
MIT License

Copyright (c) 2024 Batch ZIP Extractor

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## 📞 Suporte

### **Obtendo Ajuda**
- 📖 Consulte este README primeiro
- 🐛 Reporte bugs através das Issues
- 💡 Sugira melhorias via Pull Requests
- 📧 Entre em contato para suporte técnico

### **Informações de Debug**
Ao reportar problemas, inclua:
```
- Versão do Python
- Sistema operacional
- Tamanho e tipo dos arquivos ZIP
- Mensagens de erro completas
- Logs da aplicação
```

---

**Desenvolvido com ❤️ para simplificar a extração de arquivos ZIP em lote**

*Última atualização: Janeiro 2024*