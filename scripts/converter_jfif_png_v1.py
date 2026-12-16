import os
from PIL import Image

# 🟡 COLE O CAMINHO DA SUA PASTA ENTRE AS ASPAS ABAIXO:
CAMINHO_DA_PASTA = r"C:\Users\Usuario\Downloads\flow-videos"

def converter_jfif_para_png(pasta):
    # Verifica se o caminho digitado realmente existe
    if not os.path.exists(pasta):
        print(f"Erro: A pasta '{pasta}' não foi encontrada.")
        return

    # Contador para exibir o progresso
    contador = 0
    
    # Lista todos os arquivos da pasta
    for arquivo in os.listdir(pasta):
        # Verifica se o arquivo termina com .jfif ou .jpeg (ignora maiúsculas/minúsculas)
        if arquivo.lower().endswith(('.jfif', '.jpeg')):
            # Cria o caminho completo do arquivo de entrada
            caminho_entrada = os.path.join(pasta, arquivo)
            
            # Descobre o nome do arquivo sem a extensão antiga e adiciona .png
            nome_sem_extensao = os.path.splitext(arquivo)[0]
            novo_nome = f"{nome_sem_extensao}.png"
            caminho_saida = os.path.join(pasta, novo_nome)
            
            try:
                # Abre e converte a imagem
                with Image.open(caminho_entrada) as img:
                    img.save(caminho_saida, "PNG")
                
                contador += 1
                print(f"[{contador}] Convertido: {arquivo} ➡️ {novo_nome}")
                
            except Exception as e:
                print(f"Erro ao converter {arquivo}: {e}")

    print(f"\n🎉 Concluído! Total de {contador} imagens convertidas para PNG.")

# Executa a função
converter_jfif_para_png(CAMINHO_DA_PASTA)
