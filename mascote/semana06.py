# Semana 06: reaproveita os cards da Semana 01 (Riso, cabeçalho e rodapé da marca), limpa o texto e escreve o novo
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
SRC = "/home/claude/clinica-rsm-midia/2026-11/semana01/"
OUT = "/home/claude/conteudo/semana06/"
F = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
fnt = lambda w, s: ImageFont.truetype(F % w, s)

def limpar(img, rects):
    a = np.asarray(img).astype(np.float32)
    for (x0, y0, x1, y1), (X0, Y0, X1, Y1) in rects:   # área a limpar, janela usada para estimar o fundo
        win = a[Y0:Y1, X0:X1]
        med = cv2.medianBlur(np.ascontiguousarray(win).astype(np.uint8), 61).astype(np.float32)
        txt = (np.abs(win - med).max(axis=2) > 8).astype(np.uint8)
        txt = cv2.dilate(txt, np.ones((31, 31), np.uint8))
        ys, xs = np.nonzero(txt == 0)
        sel = np.random.default_rng(1).choice(len(ys), min(30000, len(ys)), replace=False)
        ys, xs = ys[sel], xs[sel]
        W, H = X1 - X0, Y1 - Y0
        def base(yy, xx):
            u = xx / W; v = yy / H
            return np.stack([np.ones_like(u), u, v, u*u, u*v, v*v, u**3, u*u*v, u*v*v, v**3], -1)
        A = base(ys.astype(np.float32), xs.astype(np.float32))
        gy, gx = np.mgrid[y0-Y0:y1-Y0, x0-X0:x1-X0].astype(np.float32)
        G = base(gy, gx)
        reg = a[y0:y1, x0:x1].copy(); novo = np.empty_like(reg)
        for ch in range(3):
            c, *_ = np.linalg.lstsq(A, win[ys, xs, ch], rcond=None)
            novo[..., ch] = G @ c
        novo += np.random.default_rng(2).normal(0, 0.8, novo.shape)
        t = txt[y0-Y0:y1-Y0, x0-X0:x1-X0].astype(np.float32)
        m = np.ones((y1-y0, x1-x0), np.float32); b = 30
        for k, edge in enumerate((y0 > Y0, y1 < Y1, x0 > X0, x1 < X1)):
            if not edge: continue
            r = np.linspace(0, 1, b)
            if k == 0: m[:b] *= r[:, None]
            if k == 1: m[-b:] *= r[::-1][:, None]
            if k == 2: m[:, :b] *= r[None]
            if k == 3: m[:, -b:] *= r[::-1][None]
        m = np.maximum(m, t)[..., None]
        a[y0:y1, x0:x1] = reg * (1 - m) + novo * m
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def quebrar(d, texto, f, larg):
    linhas, l = [], ""
    for p in texto.split():
        t = (l + " " + p).strip()
        if d.textlength(t, font=f) <= larg: l = t
        else: linhas.append(l); l = p
    return linhas + [l]

def card(base, rect, escuro, rotulo, titulo, itens, cta, nome, larg_txt=500, tam_tit=78):
    img = limpar(Image.open(SRC + base).convert("RGB"), rect)
    d = ImageDraw.Draw(img)
    cor_rot = (113, 190, 234) if escuro else (32, 99, 200)
    cor_tit = (255, 255, 255) if escuro else (10, 31, 68)
    cor_txt = (226, 236, 248) if escuro else (24, 44, 78)
    cor_dot = (113, 190, 234) if escuro else (32, 99, 200)
    x, y = 60, 202
    d.text((x, y), rotulo, font=fnt("Medium", 28), fill=cor_rot); y += 58
    ft = fnt("Bold", tam_tit)
    for l in quebrar(d, titulo, ft, 640):
        d.text((x, y), l, font=ft, fill=cor_tit); y += int(tam_tit * 1.13)
    y += 26
    fb = fnt("Regular", 32)
    for it in itens:
        d.ellipse((x + 2, y + 15, x + 16, y + 29), fill=cor_dot)
        for l in quebrar(d, it, fb, larg_txt):
            d.text((x + 32, y), l, font=fb, fill=cor_txt); y += 46
        y += 18
    y += 14
    fc = fnt("SemiBold", 32); w = d.textlength(cta, font=fc)
    d.rounded_rectangle((x, y, x + w + 56, y + 70), radius=35, fill=(132, 198, 250) if escuro else (14, 72, 147))
    d.text((x + 28, y + 16), cta, font=fc, fill=(10, 31, 68) if escuro else (255, 255, 255))
    assert y + 70 < 1225, (nome, y)
    img.save(OUT + nome + ".png"); img.save(OUT + nome + ".jpg", quality=92)

card("Semana01_Post2_Gastro_Azia_Festas.jpg", [((40, 185, 740, 545), (0, 150, 800, 560)), ((40, 530, 600, 1075), (0, 520, 600, 1110))], True,
     "Verão · Angiologia", "Calor e pernas inchadas?",
     ["Eleve as pernas por 20 minutos no fim do dia.",
      "Beba água e movimente as pernas no trabalho e em viagens.",
      "Inchaço em uma perna só, com dor ou vermelhidão: procure atendimento logo."],
     "Agende: (71) 98171-7113", "Semana06_Post1_Angiologia_Calor_Pernas")
card("Semana01_Post1_Pediatria_Desidratacao.jpg", [((40, 185, 740, 545), (0, 150, 800, 560)), ((40, 530, 600, 1075), (0, 520, 600, 1110))], False,
     "Férias · Pediatria", "Férias sem bagunçar o sono",
     ["De 6 a 12 anos: 9 a 12 horas de sono por dia.",
      "Telas fora do quarto e desligadas antes de dormir.",
      "Antes da volta às aulas, adiante o horário de dormir aos poucos."],
     "Agende: (71) 98171-7113", "Semana06_Post2_Pediatria_Sono_Ferias")
card("Semana01_Post3_Empresas_NR1_PGR2027.jpg", [((40, 185, 740, 545), (0, 150, 800, 560)), ((40, 530, 566, 1075), (0, 520, 566, 1110))], True,
     "Janeiro Branco · Para empresas", "Saúde mental entra no PGR",
     ["A NR-1 inclui os riscos psicossociais no gerenciamento de riscos.",
      "Avaliação por setor, sem expor nenhum colaborador.",
      "PGR, PCMSO e ASO com a mesma equipe."],
     "Empresas: (71) 98215-0627", "Semana06_Post3_Empresas_Janeiro_Branco", larg_txt=430, tam_tit=74)
print("ok")
