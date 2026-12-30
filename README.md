# kiro-key

Seleciona, entre contas Kiro autorizadas, aquela com mais créditos **incluídos no plano** disponíveis e inicia o Kiro CLI com a chave correspondente. Também permite consultar os saldos ou selecionar uma conta explicitamente.

Versão 0.1.0 · Linux · Python 3.8+ · sem dependências Python externas.

## Instalação

Pré-requisitos: Python 3 e `kiro-cli` disponível no PATH.

```sh
git clone https://github.com/maujabur/kiro-key.git
cd kiro-key
install -D -m 755 kiro-key ~/.local/bin/kiro-key
install -d -m 700 ~/.config/kiro-key
touch ~/.config/kiro-key/keys.txt
chmod 600 ~/.config/kiro-key/keys.txt
```

Certifique-se de que `~/.local/bin` esteja no PATH. Edite o arquivo de chaves local com as credenciais das contas que tem autorização para usar.

## Arquivo de chaves

Por padrão: `~/.config/kiro-key/keys.txt` (ou `$XDG_CONFIG_HOME/kiro-key/keys.txt`). Aceita uma chave por linha, com apelido opcional. Exemplo fictício:

```text
# Contas autorizadas
trabalho ksk_EXAMPLE_A
ksk_EXAMPLE_B
```

Sem apelido, o identificador é gerado a partir da linha física do arquivo (ex.: `chave-03`). Linhas vazias e comentários são ignorados; chaves e apelidos duplicados são rejeitados. O arquivo precisa pertencer ao usuário e não pode conceder acesso ao grupo ou a outros usuários. Não coloque credenciais reais em repositórios, logs ou mensagens.

## Uso

```sh
kiro-key                            # consulta e abre com o maior saldo
kiro-key list                       # só consulta e lista os saldos
kiro-key --dry-run                  # consulta e seleciona, sem abrir
kiro-key run trabalho               # abre conta explícita, sem consulta
kiro-key -f /caminho/keys.txt list  # arquivo alternativo
kiro-key -- chat --resume           # repassa argumentos ao Kiro
kiro-key --timeout 60 list          # timeout por conta, em segundos
kiro-key --version
kiro-key --help
```

A variável `KIRO_KEYS_FILE` também pode indicar outro arquivo. O diretório atual é preservado no lançamento. A chave selecionada é passada somente ao ambiente do processo filho, não ao shell pai.

## Consulta e limitações

- Consulta sequencial via `kiro-cli chat --v2 --no-interactive "/usage"` em diretório temporário vazio.
- O saldo é o limite do plano menos os créditos usados; add-ons não são contabilizados.
- Em caso de falhas parciais, o modo automático avisa e seleciona apenas entre os saldos consultados. Se nenhum saldo positivo estiver disponível, não inicia o Kiro.
- O modo `run` não verifica saldo. As chaves não aparecem na tabela nem nos diagnósticos normais do utilitário.
- Um login ativo no navegador pode prevalecer sobre `KIRO_API_KEY`. Confirme a autenticação com `kiro-cli whoami` e assegure-se de que as consultas correspondem às contas esperadas. O utilitário não altera o estado de login.
- O formato de saída e a disponibilidade do modo V2 podem mudar. O modo não interativo sem `--v2` pode enviar /usage ao modelo em vez de tratá-lo como comando local, consumindo créditos.
- Use apenas contas autorizadas, conforme os termos do serviço.

## Testes

```sh
python3 -m unittest discover -s tests -v
```

Os testes usam uma CLI fictícia, sem rede, sem chaves reais e sem consumir créditos. Consulta e seleção dry-run também foram validadas pelo responsável no Linux com a CLI real, em 29/12/2026. O lançamento real ainda não foi confirmado; o repasse de ambiente, argumentos e diretório está coberto por simulação.

## Referências

- [Comandos do Kiro CLI](https://kiro.dev/docs/cli/reference/slash-commands/)
- [Autenticação do Kiro CLI](https://kiro.dev/docs/cli/authentication/)
