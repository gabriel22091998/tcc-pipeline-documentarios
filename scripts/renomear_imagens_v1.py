import os
import re

# ========================================================
# CONFIGURAÇÃO: Defina os caminhos corretamente aqui
# ========================================================

# 1. Onde está o seu arquivo de texto (ex: C:\Users\Usuario\Downloads)
pasta_do_texto = r"C:\Users\Usuario\Downloads"

# 2. Onde estão suas imagens (ex: C:\Users\Usuario\Imagens\Projeto)
pasta_das_imagens = r"C:\Users\Usuario\Downloads\flow-videos"

nome_arquivo_texto = "Novo Documento de Texto (10).txt"

# ========================================================
# SCRIPT
# ========================================================

caminho_completo_txt = os.path.join(pasta_do_texto, nome_arquivo_texto)

# Verifica se o arquivo existe
if not os.path.exists(caminho_completo_txt):
    print(f"Erro: Arquivo não encontrado em: {caminho_completo_txt}")
    exit()

# Lê os tempos
with open(caminho_completo_txt, "r", encoding="utf-8") as f:
    conteudo = f.read()

tempos = re.findall(r"\[\d{2}:\d{2}\]", conteudo)

# Lista as imagens na pasta separada
extensoes_validas = ('.png', '.jpg', '.jpeg', '.webp', '.jfif', '.jiff')
arquivos_imagem = sorted([f for f in os.listdir(pasta_das_imagens) if f.lower().endswith(extensoes_validas)])

print(f"Tempos lidos: {len(tempos)} | Imagens encontradas: {len(arquivos_imagem)}")

# Renomeia
for i, nome_antigo in enumerate(arquivos_imagem):
    if i < len(tempos):
        # AQUI ESTÁ A MUDANÇA: substituímos o ':' por '-' para evitar o erro do Windows
        tempo_formatado = tempos[i].replace(":", "-")
        
        novo_nome = f"{tempo_formatado} {nome_antigo}"
        
        caminho_antigo = os.path.join(pasta_das_imagens, nome_antigo)
        caminho_novo = os.path.join(pasta_das_imagens, novo_nome)
        
        try:
            os.rename(caminho_antigo, caminho_novo)
            print(f"Renomeado: {nome_antigo} -> {novo_nome}")
        except Exception as e:
            print(f"Erro ao renomear {nome_antigo}: {e}")

print("\nProcesso finalizado!")