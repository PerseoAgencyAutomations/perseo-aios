# tools/segredo

O Claude usa uma chave de `secrets/` num comando sem ver o valor.

Problema que resolve: o `.claude/settings.json` proíbe o Claude de ler `secrets/`, mas muita tarefa precisa da chave (chamar uma API, subir um deploy). Sem isto, o caminho é colar a chave no chat, e chave colada no chat está queimada.

## Uma vez: instalar como root

A cópia que vale é a de root, que o Claude não consegue alterar. A do repo é só a fonte.

1. Abra `tools/segredo/usar` e troque `REPO = "/caminho/do/seu/aios"` pelo caminho do seu repo.
2. Instale:

```bash
sudo install -d -o root -g root -m 755 /usr/local/lib/segredo
sudo install -o root -g root -m 755 tools/segredo/usar /usr/local/lib/segredo/
```

Toda mudança no código do repo só vale depois de rodar o `sudo install` de novo. O `.claude/settings.json` já libera o caminho instalado.

Precisa de `python3` e, com a janela ligada, de `zenity` e de uma sessão gráfica em `:0`.

## Como o Claude usa

```bash
/usr/local/lib/segredo/usar NOME [--var VAR] [--motivo TEXTO] [--timeout S] [--home-real] -- comando args...
```

- `NOME` é um arquivo em `secrets/` (o conteúdo inteiro é a chave) ou `ARQUIVO:CHAVE` (a linha `CHAVE=valor` de um arquivo no estilo `.env`).
- A chave vai só pro comando, na variável `VAR` (padrão: `CHAVE`, ou o nome do arquivo em maiúsculas).
- O comando roda sem shell. Pra usar a variável dentro de um argumento: `bash -c 'curl -H "Authorization: Bearer $VAR" ...'`.
- O comando roda com ambiente limpo: PATH só do sistema (`/usr/local/bin:/usr/bin:/bin`), nenhuma variável de quem chamou e HOME numa pasta vazia temporária. Programa fora do sistema vai pelo caminho completo.
- `--home-real` usa a sua pasta pessoal, pra ferramenta que precisa do login dela. A janela avisa, porque aí entram `~/.curlrc`, `~/.gitconfig` e afins.
- `--timeout` vai até 3600 s. O padrão é 300 s.
- Exemplo (nome de arquivo inventado): `/usr/local/lib/segredo/usar minha-chave.txt --var TOKEN --motivo "listar recursos" -- bash -c 'curl -s -H "Authorization: Bearer $TOKEN" https://api.exemplo.com/v1/itens'`

## A janela de Permitir

Com `JANELA = True` (o padrão), cada uso abre uma janela com o nome do segredo, os avisos, o **comando exato** com o programa pelo caminho completo, a pasta e o motivo.

- Quebra de linha, caractere invisível ou de direção aparecem como `⟦U+XXXX⟧`, pra nada ficar escondido.
- **Atenção** aparece quando o programa pode rodar código ou configuração que não está na janela, quando ele fica fora das pastas do sistema e quando o comando usa a sua pasta pessoal.
- "Permitir esta vez" roda uma vez.
- "Negar" ou 3 minutos sem resposta não rodam nada e contam na trava: 3 recusas em 10 minutos travam por 10 minutos.
- Um pedido por vez: com uma janela aberta, o segundo pedido é recusado na hora.

Com `JANELA = False`, o comando roda direto. Mais cômodo, menos seguro: nada impede um comando de mandar a chave pra fora, e o que sobra é a saída sem o valor e o log.

## O que protege e o que não

**Protege contra** o Claude errar ou ser levado por instrução maliciosa escondida numa página, num arquivo ou num e-mail:
- o valor não volta pro Claude: a saída traz `[SEGREDO]` no lugar, também em base64, URL, JSON e hex;
- com a janela ligada, nada roda sem você ler o comando e clicar em Permitir;
- cada uso fica em `~/.local/state/segredo/usos.log`, sem o valor.

**Não protege contra:**
- O comando que recebe a chave. Ele pode guardá-la ou mandá-la pra fora. O que recebe um segredo pode ficar com ele: a trava real é você ler o comando.
- Um programa que ataque de propósito o seu usuário no Linux. Numa sessão X11, quem roda como você pode ler o teclado, clicar em janelas (até no Permitir), carregar biblioteca no processo (`LD_PRELOAD`, recusado quando vem visível) ou ler o ambiente do comando em `/proc`.
- A redação da saída é rede de segurança, não garantia. Valor com menos de 6 caracteres não é redigido.

## Teste

```bash
python3 -I tools/segredo/teste.py
```

Roda com segredo falso em pasta temporária, sem janela de verdade e sem tocar em `secrets/`. No modo de teste (`SEGREDO_TESTE_DIR`, nunca dentro de `secrets/`) só vale segredo que começa com `FALSO-`.
