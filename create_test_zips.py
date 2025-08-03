#!/usr/bin/env python3
"""
Script para criar arquivos ZIP de teste para demonstrar o Batch ZIP Extractor.
Este script cria alguns arquivos ZIP com diferentes estruturas para testar a aplicação.
"""

import zipfile
import os
from pathlib import Path

def create_test_files():
    """Cria arquivos ZIP de teste"""
    
    # Criar diretório de teste
    test_dir = Path("test_zips")
    test_dir.mkdir(exist_ok=True)
    
    # Test ZIP 1: Arquivo simples
    with zipfile.ZipFile(test_dir / "projeto1.zip", 'w') as zf:
        # Criar alguns arquivos de texto
        zf.writestr("readme.txt", "Este é o projeto 1\nContém arquivos de exemplo")
        zf.writestr("config.ini", "[settings]\nversion=1.0\ndebug=true")
        zf.writestr("src/main.py", "# Arquivo principal\nprint('Hello from projeto1!')")
        zf.writestr("src/utils.py", "# Utilitários\ndef helper_function():\n    return 'Helper'")
        zf.writestr("docs/manual.txt", "Manual do usuário\nVersão 1.0")
    
    # Test ZIP 2: Estrutura mais complexa
    with zipfile.ZipFile(test_dir / "projeto2.zip", 'w') as zf:
        zf.writestr("README.md", "# Projeto 2\nEste é um projeto mais complexo")
        zf.writestr("package.json", '{"name": "projeto2", "version": "2.0.0"}')
        zf.writestr("src/components/header.js", "// Componente Header\nexport default Header;")
        zf.writestr("src/components/footer.js", "// Componente Footer\nexport default Footer;")
        zf.writestr("src/styles/main.css", "body { margin: 0; padding: 0; }")
        zf.writestr("tests/unit/test1.js", "// Teste unitário 1\ndescribe('Test', () => {});")
        zf.writestr("assets/images/logo.svg", "<svg><!-- Logo SVG --></svg>")
    
    # Test ZIP 3: Arquivo com nomes longos (para testar MAX_PATH)
    with zipfile.ZipFile(test_dir / "projeto_com_nomes_longos.zip", 'w') as zf:
        zf.writestr("arquivo_normal.txt", "Arquivo com nome normal")
        
        # Criar um caminho muito longo
        long_path = "pasta_com_nome_muito_longo_que_pode_causar_problemas/" + \
                   "subpasta_tambem_com_nome_extremamente_longo_para_testar_limites/" + \
                   "mais_uma_subpasta_com_nome_ainda_mais_longo_para_garantir_que_exceda_limite/" + \
                   "arquivo_com_nome_extremamente_longo_que_definitivamente_vai_exceder_o_limite_de_260_caracteres_do_windows_max_path.txt"
        
        zf.writestr(long_path, "Este arquivo tem um caminho muito longo")
        zf.writestr("outro_arquivo_normal.txt", "Outro arquivo normal")
    
    # Test ZIP 4: Arquivo pequeno
    with zipfile.ZipFile(test_dir / "config_backup.zip", 'w') as zf:
        zf.writestr("config.json", '{"app": "test", "version": "1.0"}')
        zf.writestr("settings.ini", "[app]\nname=TestApp\nversion=1.0")
    
    print(f"Arquivos ZIP de teste criados em: {test_dir.absolute()}")
    print("\nArquivos criados:")
    for zip_file in test_dir.glob("*.zip"):
        print(f"  - {zip_file.name}")
    
    print("\nAgora você pode usar estes arquivos para testar o Batch ZIP Extractor!")
    print("Execute: python zip_extractor_gui.py")

if __name__ == "__main__":
    create_test_files()