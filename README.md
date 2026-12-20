# Tarja de Dados Pessoais com OCR

**Português** · [English](README.en.md)

Encontrar dados pessoais (CPF, telefone, e-mail e nomes) em prints e fotos e cobri-los
com tarja preta antes que entrem em relatórios para clientes.

> **Nenhuma imagem real está neste repositório.** Os prints de exemplo são criados pelo
> script `src/make_samples.py`, com nomes, CPFs e telefones inventados.

![Antes e depois da tarja](docs/before_after.png)

## Problema

Prints de conversas, propostas comerciais e fotos de documentos costumam misturar informação
útil (preços, condições, prazos) com dados pessoais (CPF, telefone, nomes). Antes de usar essas
imagens em relatórios ou compartilhá-las, é preciso esconder os dados pessoais. Fazer isso à mão
é lento e fácil de errar, e a LGPD exige cuidado.

## Dados

12 prints falsos e um gabarito (`samples/ground_truth.json`) que diz o que é pessoal e o que é
comercial, para medir o resultado.

## Ferramentas

Python · Tesseract OCR (pytesseract) · Pillow · expressões regulares

## Método

1. **OCR**: lê cada imagem e guarda a posição de cada palavra.
2. **Detecção**:
   - CPF no formato 000.000.000-00, com conferência dos dígitos verificadores
   - telefone fixo ou celular, com ou sem DDD
   - e-mail
   - nomes que vêm depois de rótulos como "Responsável:" ou "Aluno(a):"
3. **Tarja**: desenha um retângulo preto sobre as palavras encontradas, numa cópia.
   O arquivo original nunca é alterado.
4. **Registro**: `output/redaction_log.csv` lista arquivo, tipo, texto encontrado e posição,
   para que uma pessoa possa revisar.
5. **Avaliação** (`evaluate.py`): roda o OCR de novo nas imagens com tarja e confere duas coisas.
   - **Vazamentos**: dado pessoal que ainda pode ser lido. A meta é 0.
   - **Preservação**: valor comercial que continua legível. A meta é 100%.

## Resultados

Nos prints sintéticos:

| Métrica | Resultado |
|---|---|
| Dados pessoais tarjados | 48 de 48 |
| Vazamentos | 0 |
| Valores comerciais preservados | 24 de 24 (100%) |

## Limitações

- O OCR erra com letra manuscrita, fotos tortas e pouco contraste. Por isso a revisão humana
  continua no processo.
- Nomes sem rótulo (no meio de uma conversa, por exemplo) não são detectados. Um próximo passo
  seria usar reconhecimento de entidades (NER).

## Como rodar

```bash
sudo apt install tesseract-ocr tesseract-ocr-por   # macOS: brew install tesseract tesseract-lang
pip install -r requirements.txt
./run_demo.sh
```

## O que aprendi

Aprendi que proteger dados pessoais não pode depender só de atenção humana: com regras claras, dá para automatizar a maior parte do trabalho e medir se funcionou. Criar um gabarito com dados falsos me ensinou a avaliar o resultado com números, contando vazamentos e o que foi preservado. Também ficou claro que a revisão humana continua necessária nos casos que o OCR não lê bem.
