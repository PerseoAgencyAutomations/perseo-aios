# Log de decisões

Registro das decisões que importam e do porquê de cada uma. Só cresce: entrada antiga não se edita. Mudou de ideia, escreva uma entrada nova que substitui a anterior.

Formato de cada entrada:

```
## AAAA-MM-DD · Título curto

**Decisão:** o que foi decidido.

**Why:** o motivo, as restrições e o que faria mudar de ideia.

**Alternativas:** o que mais estava na mesa.

**Owner:** quem responde por isso.
```

Depois de escrever, regenere o índice: `python3 tools/decisions-index.py`.

---

## 2026-12-15 · O núcleo sai sozinho e os módulos vêm depois

**Decisão:** a primeira versão pública traz só o núcleo: roteamento, regras de trabalho, decisões, pendências, wiki, checagem do sistema, depuração, segredo e backup. Cada capacidade de negócio (marketing, mercado, automação, vídeo) entra depois como módulo, revisado um por vez.

**Why:** o núcleo é o que serve pra qualquer negócio. Módulo revisado sozinho é mais fácil de conferir do que tudo de uma vez.

**Alternativas:** publicar tudo junto, descartado por ser grande demais pra revisar com cuidado.

**Owner:** operador.
