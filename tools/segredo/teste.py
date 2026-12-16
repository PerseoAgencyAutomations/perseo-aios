"""Teste do tools/segredo/usar sem janela: segredo falso em pasta temporária, clique simulado.

Uso: python3 -I tools/segredo/teste.py
Não toca em secrets/. Só a função que abre a janela é trocada, dentro deste processo;
o texto da janela, as checagens e o comando rodam de verdade.
"""
import io
import os
import subprocess
import sys
import tempfile
import time
from contextlib import redirect_stderr, redirect_stdout
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader

AQUI = os.path.dirname(os.path.realpath(__file__))
spec = spec_from_loader("usar", SourceFileLoader("usar", os.path.join(AQUI, "usar")))
usar = module_from_spec(spec)
spec.loader.exec_module(usar)
PERMITE, NEGA = True, False

falhas = []
janelas = []
JANELA_REAL = usar.janela  # a de verdade, antes do roda() trocar
usar.JANELA = True  # as checagens da janela rodam com ela ligada; a desligada tem checagem própria


def confere(nome, cond):
    print(("ok   " if cond else "FALHA") + " " + nome)
    if not cond:
        falhas.append(nome)


def roda(argv, permite):
    janelas.clear()

    def janela(titulo, texto):
        janelas.append(texto)
        if not permite:
            raise usar.Recusa("o operador negou")
    usar.janela = janela
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        cod = usar.main(list(argv))
    return cod, out.getvalue(), err.getvalue()


with tempfile.TemporaryDirectory() as base, tempfile.TemporaryDirectory() as fora:
    os.environ["SEGREDO_TESTE_DIR"] = base
    usar.ESTADO = os.path.join(base, "estado")
    VALOR = "FALSO-AbC123xyz/+=valor"
    open(os.path.join(base, "chave-teste"), "w").write(VALOR + "\n")
    open(os.path.join(base, "app.env"), "w").write('OUTRA=1\nexport API_KEY="FALSO-doenv-999"\n')
    open(os.path.join(base, "real"), "w").write("sk-real-nao-falso\n")
    open(os.path.join(base, "binario"), "wb").write(b"FALSO-\xff\xfe\n")
    open(os.path.join(fora, "alvo"), "w").write("FALSO-fora-da-pasta\n")
    os.symlink(os.path.join(fora, "alvo"), os.path.join(base, "link"))

    # uso normal e redação
    eco = ["bash", "-c", 'echo "puro=$CHAVE"; printf %s "$CHAVE" | base64 -w0; echo; '
                         'python3 -I -c "import os,urllib.parse;print(urllib.parse.quote(os.environ[\'CHAVE\'],safe=\'\'))"; '
                         'printf "user:%s" "$CHAVE" | base64 -w0; echo; printf %s "$CHAVE" | od -An -tx1 | tr -d " \\n"; echo']
    cod, out, err = roda(["chave-teste", "--var", "CHAVE", "--motivo", "teste", "--"] + eco, PERMITE)
    confere("Permitir roda o comando", cod == 0)
    confere("valor puro não aparece na saída", VALOR not in out)
    confere("valor em base64, URL, base64 de user:valor e hex também somem",
            out.count("[SEGREDO]") == 5)
    confere("janela mostra o programa pelo caminho completo", "/usr/bin/bash" in janelas[0])
    usar.JANELA = False
    cod, out, _ = roda(["chave-teste", "--", "bash", "-c", 'echo "[$CHAVE_TESTE]"'], NEGA)
    confere("janela desligada: roda sem abrir janela e ainda tira o valor da saída",
            cod == 0 and not janelas and out.strip() == "[[SEGREDO]]")
    cod, _, err = roda(["../x", "--", "true"], NEGA)
    confere("janela desligada: NOME fora da pasta continua recusado", cod in (2, usar.EXIT_NEGADO))
    usar.JANELA = True

    cod, out, err = roda(["app.env:API_KEY", "--", "bash", "-c", 'echo "[$API_KEY]"'], PERMITE)
    confere("ARQUIVO:CHAVE lê a linha do .env", cod == 0 and out.strip() == "[[SEGREDO]]")

    # ambiente de quem chama não passa
    marca = os.path.join(fora, "bash_env_rodou")
    open(os.path.join(fora, "x.sh"), "w").write(f"touch {marca}\n")
    os.environ.update({"LD_PRELOAD": "/nao/existe.so"})
    cod, out, err = roda(["chave-teste", "--", "true"], PERMITE)
    confere("chamada com LD_PRELOAD é recusada", cod == usar.EXIT_NEGADO and "LD_PRELOAD" in err)
    os.environ.pop("LD_PRELOAD")
    os.environ.update({"BASH_ENV": os.path.join(fora, "x.sh"), "AGENTE_X": "1", "NODE_OPTIONS": "--require /x.js"})
    falso = os.path.join(fora, "bin")
    os.makedirs(falso)
    open(os.path.join(falso, "bash"), "w").write("#!/bin/sh\necho FALSO_BASH\n")
    os.chmod(os.path.join(falso, "bash"), 0o755)
    os.environ["PATH"] = falso + ":" + os.environ["PATH"]
    cod, out, err = roda(["chave-teste", "--", "bash", "-c", 'env | cut -d= -f1 | sort | tr "\\n" " "; echo; echo "PATH=$PATH"'], PERMITE)
    confere("BASH_ENV de quem chama não roda", not os.path.exists(marca))
    confere("variável de quem chama não chega no comando", "AGENTE_X" not in out and "NODE_OPTIONS" not in out)
    confere("bash falso no PATH de quem chama não é usado", "FALSO_BASH" not in out and cod == 0)
    confere("comando recebe o PATH fixo do sistema", f"PATH={usar.PATH_FIXO}" in out)
    for k in ("BASH_ENV", "AGENTE_X", "NODE_OPTIONS"):
        os.environ.pop(k)
    confere("janela também roda com ambiente limpo",
            "LD_PRELOAD" not in usar.env_janela("/tmp/x") and usar.env_janela("/tmp/x")["PATH"] == usar.PATH_FIXO)
    confere("janela roda sem a pasta pessoal (tema e config de GTK não entram)",
            usar.env_janela("/tmp/x")["HOME"] == "/tmp/x" and usar.env_janela("/tmp/x")["GSETTINGS_BACKEND"] == "memory")

    # negações
    cod, out, err = roda(["chave-teste", "--", "bash", "-c", "echo rodou"], NEGA)
    confere("Negar não roda", cod == usar.EXIT_NEGADO and "negou" in err and out == "")
    cod, _, err = roda(["app.env:NAO_TEM", "--", "true"], NEGA)
    confere("negado não diz se a chave existe no arquivo", "negou" in err and "NAO_TEM" not in err)
    cod, _, err = roda(["real", "--", "true"], PERMITE)
    confere("modo de teste recusa segredo sem FALSO-", cod == usar.EXIT_NEGADO and "FALSO-" in err)
    cod, _, err = roda(["link", "--", "true"], PERMITE)
    confere("link pra fora da pasta é recusado", cod == usar.EXIT_NEGADO and "fora da pasta" in err)
    cod, _, err = roda(["binario", "--", "true"], PERMITE)
    confere("segredo que não é texto nega sem traceback", cod == usar.EXIT_NEGADO and "Traceback" not in err)
    os.environ["SEGREDO_TESTE_DIR"] = os.path.join(usar.REPO, "secrets", "nao-existe")
    cod, _, err = roda(["chave-teste", "--", "true"], PERMITE)
    confere("usar recusa modo de teste dentro de secrets/", cod == usar.EXIT_NEGADO and "secrets" in err)
    os.environ["SEGREDO_TESTE_DIR"] = base

    for nome in ["../x", "a/b", ".oculto", ".", "", "chave-teste\n"]:
        cod, _, _ = roda([nome, "--", "true"], PERMITE)
        confere(f"NOME {nome!r} recusado", cod in (2, usar.EXIT_NEGADO))
    for var in ["PATH", "LD_PRELOAD", "minuscula", "1X", "OK\n"]:
        cod, _, _ = roda(["chave-teste", "--var", var, "--", "true"], PERMITE)
        confere(f"VAR {var!r} recusada", cod == 2)

    # janela fiel
    cod, _, err = roda(["chave-teste", "--", "bash", "-c", "echo " + "a" * 1500], PERMITE)
    confere("comando longo demais pra janela é recusado", cod == usar.EXIT_NEGADO and "longo demais" in err)
    v = usar.visivel("a\nb\\n‮c<b>​")
    confere("janela mostra quebra, barra, bidi, marcação e invisível como texto",
            "⟦U+000A⟧" in v and "\\\\n" in v and "⟦U+202E⟧" in v and "&lt;b&gt;" in v and "⟦U+200B⟧" in v)
    confere("janela avisa quando interpretador roda arquivo", any("pode rodar código" in x for x in usar.avisos(["/usr/bin/python3", "x.py"])))
    confere("bash -e x.sh avisa (-e não é código inline no bash)", any("pode rodar código" in x for x in usar.avisos(["/usr/bin/bash", "-e", "x.sh"])))
    confere("bash -c não avisa", not usar.avisos(["/usr/bin/bash", "-c", "echo oi"]))
    confere("programa fora da lista curta avisa", any("pode rodar código" in x for x in usar.avisos(["/usr/bin/git", "push"])))
    confere("--home-real avisa", any("pasta pessoal" in x for x in usar.avisos(["/usr/bin/curl", "x"], True)))
    cod, _, err = roda(["chave-teste", "--var", "A" * 65, "--", "true"], PERMITE)
    confere("VAR longa demais recusada", cod == 2)
    funda = fora
    while len(funda) < 320:
        funda = os.path.join(funda, "p" * 40)
    os.makedirs(funda)
    antes = os.getcwd()
    os.chdir(funda)
    cod, _, err = roda(["chave-teste", "--", "true"], PERMITE)
    os.chdir(antes)
    confere("pasta com caminho longo demais pra janela é recusada", cod == usar.EXIT_NEGADO and "longo demais" in err)
    cod, out, _ = roda(["chave-teste", "--", "bash", "-c", 'echo "$HOME"'], PERMITE)
    confere("comando roda com HOME vazio e temporário", out.strip() != usar.CASA and "segredo-home-" in out)
    cod, out, _ = roda(["chave-teste", "--home-real", "--", "bash", "-c", 'echo "$HOME"'], PERMITE)
    confere("--home-real usa a pasta pessoal", out.strip() == usar.CASA)
    os.environ["DISPLAY"] = ":99"
    confere("janela vai pra tela :0 mesmo com DISPLAY trocado", usar.env_janela("/tmp/x")["DISPLAY"] == ":0")
    confere("python3 -c avisa (importa módulo da pasta atual)", any("pode rodar código" in x for x in usar.avisos(["/usr/bin/python3", "-c", "import json"])))
    confere("python3 -I -c não avisa", not usar.avisos(["/usr/bin/python3", "-I", "-c", "print(1)"]))
    confere("node -e avisa", any("pode rodar código" in x for x in usar.avisos(["/usr/bin/node", "-e", "require('x')"])))
    confere("janela avisa programa fora do sistema", any("fora das pastas" in x for x in usar.avisos([os.path.join(fora, "bin", "bash")])))

    # janela de verdade com zenity falso: só a saída 0 libera
    def zenity_falso(nome, corpo):
        caminho = os.path.join(fora, nome)
        open(caminho, "w").write("#!/bin/sh\n" + corpo + "\n")
        os.chmod(caminho, 0o755)
        return caminho

    def decide(corpo):
        usar.ZENITY = zenity_falso("zenity-" + str(abs(hash(corpo))), corpo)
        try:
            JANELA_REAL("t", "x")
            return "permitiu"
        except usar.Recusa:
            return "recusa"
        except usar.Negado:
            return "negado"
    argumentos = os.path.join(fora, "zenity-args")
    confere("zenity saiu 0: permite", decide(f'printf "%s\\n" "$@" > {argumentos}; exit 0') == "permitiu")
    confere("janela abre com Negar como padrão do Enter", "--default-cancel" in open(argumentos).read().split("\n"))
    for codigo in (1, 5, 255, 2):
        confere(f"zenity saiu {codigo}: conta como recusa", decide(f"exit {codigo}") == "recusa")
    confere("Negar com aviso do GTK citando display ainda conta na trava",
            decide('echo "Gtk-WARNING: display scale" >&2; exit 1') == "recusa")
    confere("tela que não abre fica fora da trava", decide('echo "cannot open display: :0" >&2; exit 1') == "negado")
    usar.ZENITY = os.path.join(fora, "nao-existe")
    try:
        JANELA_REAL("t", "x")
        sem_zenity = "permitiu"
    except usar.Recusa:
        sem_zenity = "recusa"
    except usar.Negado:
        sem_zenity = "negado"
    confere("sem zenity, sem uso", sem_zenity == "negado")
    usar.ZENITY = "/usr/bin/zenity"

    # tempo
    t0 = time.time()
    cod, _, err = roda(["chave-teste", "--timeout", "1", "--", "bash", "-c", "sleep 20 & sleep 20"], PERMITE)
    confere("estouro de tempo para o grupo inteiro e volta logo", cod == 124 and time.time() - t0 < 8)

    # pedido já aberto
    import fcntl
    os.makedirs(usar.ESTADO, exist_ok=True)
    segura = open(os.path.join(usar.ESTADO, "trava.lock"), "w")
    fcntl.flock(segura, fcntl.LOCK_EX)
    cod, _, err = roda(["chave-teste", "--", "true"], PERMITE)
    confere("segundo pedido com janela aberta é recusado na hora", cod == usar.EXIT_NEGADO and "já tem um pedido" in err)
    segura.close()

    # trava: negar também conta
    def sem_tela(titulo, texto):
        raise usar.Negado("a janela não abriu na tela (erro de display, não conta na trava)")
    usar.janela = sem_tela
    antes_falhas = len(usar.falhas_recentes(time.time()))
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        for _ in range(3):
            usar.main(["chave-teste", "--", "true"])
    confere("erro de display não conta na trava", len(usar.falhas_recentes(time.time())) == antes_falhas)

    def nega(titulo, texto):
        raise usar.Recusa("o operador negou")
    usar.janela = nega
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        for _ in range(3):
            usar.main(["chave-teste", "--", "true"])
    cod, _, err = roda(["chave-teste", "--", "true"], PERMITE)
    confere("3 negações travam: nem Permitir abre a janela", cod == usar.EXIT_NEGADO and "travado" in err and not janelas)
    os.remove(os.path.join(usar.ESTADO, "falhas.json"))
    cod, _, _ = roda(["chave-teste", "--", "true"], PERMITE)
    confere("depois da trava, Permitir volta a rodar", cod == 0)
    r = subprocess.run([sys.executable, "-I", "-c",
                        "from importlib.machinery import SourceFileLoader as L;from importlib.util import module_from_spec as m, spec_from_loader as s;"
                        f"sp=s('u',L('u','{os.path.join(AQUI, 'usar')}'));u=m(sp);sp.loader.exec_module(u);print(u.ESTADO)"],
                       capture_output=True, text=True, env=dict(os.environ, HOME=tempfile.mkdtemp(dir=fora)))
    import pwd
    confere("trocar HOME não muda onde fica a trava e o log",
            r.stdout.strip() == os.path.join(pwd.getpwuid(os.getuid()).pw_dir, ".local/state/segredo"))

    log = open(os.path.join(usar.ESTADO, "usos.log")).read()
    confere("log não guarda valor", "FALSO-AbC123" not in log and "FALSO-doenv" not in log)

print(f"\n{len(falhas)} falha(s)" if falhas else "\ntudo ok")
sys.exit(1 if falhas else 0)
