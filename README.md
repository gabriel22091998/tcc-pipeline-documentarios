# Pacote de replicação — Pipeline Semiautomatizado de Documentários com IA

Material suplementar do TCC **"Pipeline Semiautomatizado de Geração de Documentários com Inteligência Artificial"** (UniCarioca, 2026), de Gabriel Pereira Teixeira, orientado por Ana Carolina Carius.

O pacote reúne os artefatos usados na coleta descrita no artigo: os três scripts próprios de montagem, o prompt mestre, a planilha de coleta e o registro de versões da configuração congelada em 24/09/2026.

## Conteúdo

| Arquivo | O que é |
|---|---|
| `scripts/montar_video_v1.py` | Lê as imagens nomeadas com timestamp `[MM-SS]`, dá a cada uma duração até o timestamp seguinte e monta o MP4 com o WAV usando FFmpeg (h264_amf na GPU, com fallback para libx264) ou MoviePy. |
| `scripts/renomear_imagens_v1.py` | Ordena os arquivos baixados e aplica a tabela de/para quando falta imagem na sequência. |
| `scripts/converter_jfif_png_v1.py` | Recodifica JFIF e WebP para PNG antes da montagem. |
| `prompt_master/prompt_master_v1.txt` | Prompt mestre em quatro estágios (roteiro, prompts visuais, metadados), com regras de operador. |
| `planilha/planilha_coleta.xlsx` | Planilha de coleta: abas Instruções, Coleta, Falhas, Resumo e Custos. Tempos em formato de duração do Excel; totais por fórmula. |
| `registros/versoes.txt` | Caderno de laboratório: configuração congelada, versões das ferramentas, decisões e incidentes. |
| `figuras/` | Figura 1 (pipeline, duas linhas) e Figura 2 (excesso de duração por vídeo) em PNG. |

## Requisitos

- Python 3.10 ou superior com `Pillow`, `numpy` e, para a montagem via MoviePy, `moviepy` 1.x ou 2.x.
- FFmpeg no PATH (testado com o build de 02/07/2026). GPU AMD opcional acelera a codificação com `h264_amf`; sem ela o script cai para `libx264` em CPU.
- Ferramentas comerciais usadas no fluxo: Claude (roteiro, prompts visuais e metadados), ElevenLabs (narração), Audacity (junção do WAV), Descript (timestamps), Google Flow com a extensão FlowForge Pro Veo AI Automator (imagens) e Upscayl (upscale).

## Como o pipeline foi executado

1. Roteiro no Claude, em quatro estágios com trava: cada estágio só avança com entrada humana.
2. Narração no ElevenLabs, em trechos, reunida em um WAV único no Audacity.
3. Timestamps extraídos no Descript.
4. Prompts visuais no Claude, em lotes de 20.
5. Imagens geradas no Google Flow e baixadas em lote.
6. Upscale no Upscayl.
7. Montagem: as imagens recebem nome `[MM-SS] descricao.png`, são conferidas e convertidas, e o script de montagem gera o MP4.
8. Metadados (título, descrição, tags) no Claude.

A orquestração entre etapas é **manual**: o operador move arquivos, cola textos e confere as saídas. O que está automatizado são as etapas 7 e partes de 5 e 6.

### Rodando a montagem

Edite o bloco `CONFIG` no início de `montar_video_v1.py`:

```python
PASTA_IMAGENS = r"C:\caminho\para\as\imagens"
ARQUIVO_AUDIO = r"C:\caminho\para\narracao.wav"   # None = detecta .wav na pasta
ARQUIVO_SAIDA = "video_final.mp4"
RESOLUCAO     = (1920, 1080)
FPS           = 30
USAR_GPU_AMD  = True
```

e execute:

```bash
python scripts/montar_video_v1.py
```

Os caminhos acima são exemplos de máquina local; não há dependência de diretórios específicos.

## Planilha de coleta

- `Coleta`: uma linha por vídeo (V01 a V12, mais os pilotos P1 a P3). Colunas de tempo em formato de duração do Excel (`[h]:mm:ss`). `Total_auto_registrado` e `Total_manual_registrado` somam as colunas de tempo por fórmula; `Custo_R$` puxa da aba `Custos`.
- `Falhas`: uma linha por defeito, com código, vídeo, data, etapa, descrição e decisão.
- `Resumo`: calcula sozinho a partir de `Coleta` e `Falhas`.
- `Custos`: itens de custo e observações.

Valores estimados levam a marca † e ficam fora dos agregados de tempo por etapa.

## Dados e resultados

- Canal: https://youtube.com/@entropia2026, com os 12 vídeos de protocolo publicados entre 13/10 e 23/11/2026.
- Resultados principais do artigo: 11 dos 12 vídeos passaram do teto de 14 minutos, com excesso mediano de 39 s; 2.391 imagens; 54.679 caracteres medidos em 5 vídeos; tempo composto de cerca de 2h48 por vídeo, com a ressalva de que apenas V01 e V02 tinham todas as etapas previstas cronometradas, com o Flow aproximado neles.

## Limitações e uso pretendido

- Não houve baseline manual medido: a comparação com produção manual usa estimativas de literatura cinzenta e é exploratória.
- Sete dos 12 vídeos (V03 a V09) tiveram tempos estimados e ficaram fora dos agregados. O Flow foi cronometrado em um só vídeo (V10).
- A conferência das fontes citadas nos roteiros foi parcial e não sistemática.
- **Contas gratuitas:** durante a coleta, contas gratuitas adicionais foram usadas para contornar a cota do ElevenLabs. Isso contraria os termos do serviço e está registrado no artigo como desvio metodológico. **Não reproduza esse arranjo.** Em operação regular, o custo é o do plano pago compatível com o volume (cerca de 87 mil caracteres por mês, dentro do plano Creator; aproximadamente US$ 2,50 por vídeo).

Este material é publicado para fins de verificação acadêmica e reprodução do estudo.

## Citação

TEIXEIRA, Gabriel Pereira; CARIUS, Ana Carolina. **Pipeline Semiautomatizado de Geração de Documentários com Inteligência Artificial**. 2026. Trabalho de Conclusão de Curso — Centro Universitário Carioca (UniCarioca), Rio de Janeiro, 2026.

## Contato

gabrielpereira1101@gmail.com
