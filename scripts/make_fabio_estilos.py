"""Estilos E1, E2, E3, E5, E8, E9 do catálogo "estilo Fábio" (mentor/benchmark/ESTILOS-FABIO.md). 10 s, 1080x1920.
Spec (json): saida, nome, estilo (E1|E2|E3|E5|E8|E9), musica, e os campos do estilo:
 E1: paisagem (mp4 de fundo), titulo, texto, cta        E2: titulo, texto (bloco com ==grifo==)
 E3: titulo, texto                                      E5: titulo, itens [{ref, texto}], cta
 E8: titulo (pequeno), texto                            E9: gancho, ref, versiculo, texto
Marca-texto: ==assim==. Uso: python3 scripts/make_fabio_estilos.py specs/fabio/NOME.json
"""
import json, os, subprocess, sys, tempfile, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_fabio as mf
import musica_louvor

W, H, FPS = mf.W, mf.H, mf.FPS
fnt, words_of, wrap = mf.fnt, mf.words_of, mf.wrap
LIME, YEL = (186, 244, 108), (255, 233, 90)
INK = (22, 18, 14)


def paper(rng, top, bot, amp=7, vig=0.25):
    return mf._vig(mf._grad(top, bot) + mf._noise(rng, amp), vig).clip(0, 255).astype(np.uint8)


def para(d, text, font, x0, x1, y, fill=INK, align="left", hl=None, lh=1.28, hlpad=6):
    """Parágrafo com ==grifo==; devolve o y final. align: left|center."""
    ws = words_of(text); sp = font.getlength(" "); lines = wrap(ws, font, x1 - x0)
    step = int(font.size * lh); asc, desc = font.getmetrics()
    for ln in lines:
        wd = sum(font.getlength(w) for w, _ in ln) + sp * (len(ln) - 1)
        x = x0 if align == "left" else x0 + (x1 - x0 - wd) / 2
        # grifo por trechos contínuos
        i = 0
        while i < len(ln):
            if ln[i][1] and hl:
                j = i
                while j + 1 < len(ln) and ln[j + 1][1]:
                    j += 1
                xs = x + sum(font.getlength(w) + sp for w, _ in ln[:i]); xe = x + sum(font.getlength(w) + sp for w, _ in ln[:j + 1]) - sp
                d.rounded_rectangle((xs - hlpad, y + 4, xe + hlpad, y + step - 2), radius=8, fill=hl)
                i = j + 1
            else:
                i += 1
        for k, (w, _) in enumerate(ln):
            d.text((x, y + (step - asc - desc) // 2), w, font=font, fill=fill)
            x += font.getlength(w) + sp
        y += step
    return y


def height(text, font, mw, lh=1.28):
    return len(wrap(words_of(text), font, mw)) * int(font.size * lh)


def fit(blocks, mw, avail, sizes):
    """Maior escala em que todos os blocos [(texto, fonte_nome, tamanho_base, gap)] cabem em 'avail'."""
    sc = 1.4
    while sc > 0.5:
        tot = 0
        for t, fn, sz, gap in blocks:
            tot += gap + height(t.replace("==", "") if False else t, fnt(fn, sz * sc), mw)
        if tot <= avail:
            return sc, tot
        sc -= 0.03
    return sc, tot


def video_frame(path, rng):
    out = tempfile.mktemp(suffix=".png")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "3", "-i", path, "-frames:v", "1", out], check=True)
    im = Image.open(out).convert("RGB"); w, h = im.size
    cw = int(h * 9 / 16); x0 = (w - cw) // 2
    return im.crop((x0, 0, x0 + cw, h)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2))


# ------------------------------------------------------------ estilos
def e1(spec, rng):
    bg = video_frame(spec["paisagem"], rng)
    base = bg.convert("RGBA")
    cx0, cx1, cy0, cy1 = 90, W - 90, 300, H - 330
    card = Image.fromarray(paper(rng, (232, 205, 150), (214, 180, 120), 9, 0.45)).convert("RGBA").crop((cx0, cy0, cx1, cy1))
    m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0) + card.size, radius=26, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(3))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((cx0 + 8, cy0 + 16, cx1 + 8, cy1 + 16), radius=30, fill=(0, 0, 0, 120))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(14)))
    base.paste(card, (cx0, cy0), m)
    d = ImageDraw.Draw(base); mw = cx1 - cx0 - 120
    blocks = [(spec["titulo"], "tinos-700.ttf", 64, 0), (spec["texto"], "tinos-400.ttf", 62, 40), (spec["cta"], "lora-italic.ttf", 54, 40)]
    sc, tot = fit(blocks, mw, cy1 - cy0 - 160, None)
    y = cy0 + (cy1 - cy0 - tot) // 2
    ink = (70, 44, 22)
    for t, fn, sz, gap in blocks:
        y += gap; y = para(d, t, fnt(fn, sz * sc), cx0 + 60, cx1 - 60, y, ink, "center")
    return base.convert("RGB")


def e2(spec, rng):
    im = Image.fromarray(paper(rng, (232, 214, 176), (222, 200, 160), 6, 0.2)).convert("RGBA"); d = ImageDraw.Draw(im)
    mw = W - 200
    blocks = [(spec["titulo"], "tinos-700.ttf", 104, 0), (spec["texto"], "tinos-700.ttf", 62, 60)]
    sc, tot = fit(blocks, mw, 1300, None)
    y = 300 + (1300 - tot) // 2
    y = para(d, spec["titulo"], fnt("tinos-700.ttf", 104 * sc), 100, W - 100, y, INK, "center")
    d.line((W // 2 - 160, y + 6, W // 2 + 160, y + 6), fill=(120, 90, 50), width=4)
    y = para(d, spec["texto"], fnt("tinos-700.ttf", 62 * sc), 100, W - 100, y + 60, INK, "left", LIME + (255,))
    d.text((W - 150, 130), "12", font=fnt("tinos-400.ttf", 36), fill=(110, 90, 60))
    return im.convert("RGB")


def e3(spec, rng):
    im = Image.fromarray(paper(rng, (250, 248, 244), (240, 236, 228), 4, 0.15)).convert("RGBA"); d = ImageDraw.Draw(im)
    mw = W - 180
    blocks = [(spec["titulo"], "tinos-700.ttf", 150, 0), (spec["texto"], "tinos-400.ttf", 58, 50)]
    sc, tot = fit(blocks, mw, 1330, None)
    y = 270 + (1330 - tot) // 2
    y = para(d, spec["titulo"], fnt("tinos-700.ttf", 150 * sc), 90, W - 90, y, (10, 10, 10), "center")
    para(d, spec["texto"], fnt("tinos-400.ttf", 58 * sc), 90, W - 90, y + 50, (20, 20, 20), "left")
    return im.convert("RGB")


def e5(spec, rng):
    im = Image.fromarray(paper(rng, (226, 206, 168), (210, 184, 140), 9, 0.4)).convert("RGBA"); d = ImageDraw.Draw(im)
    mw = W - 200; y = 250
    y = para(d, spec["titulo"], fnt("tinos-700.ttf", 86), 100, W - 100, y, INK, "center")
    d.line((140, y + 4, W - 140, y + 4), fill=(110, 84, 50), width=3); y += 50
    n = len(spec["itens"]); avail = 1560 - y - 170
    sc = 1.0
    while sc > 0.5:
        tot = sum(height(it["ref"], fnt("tinos-700.ttf", 62 * sc), mw) + height(it["texto"], fnt("tinos-400.ttf", 52 * sc), mw) + 40 for it in spec["itens"])
        if tot <= avail: break
        sc -= 0.03
    for it in spec["itens"]:
        y = para(d, it["ref"], fnt("tinos-700.ttf", 62 * sc), 100, W - 100, y, INK, "left")
        y = para(d, it["texto"], fnt("tinos-400.ttf", 52 * sc), 100, W - 100, y, INK, "left", YEL + (255,)) + 40
    f = fnt("tinos-700.ttf", 80); wd = f.getlength("Amém")
    d.text(((W - wd) / 2, 1560 - 20), "Amém", font=f, fill=INK)
    d.ellipse(((W - wd) / 2 - 36, 1560 - 34, (W + wd) / 2 + 36, 1560 + 90), outline=(190, 30, 30), width=7)
    return im.convert("RGB")


def e8(spec, rng):
    base = Image.fromarray(paper(rng, (228, 200, 160), (210, 176, 134), 8, 0.3)).convert("RGBA")
    cx0, cx1, cy0, cy1 = 110, W - 110, 330, H - 380
    card = Image.fromarray(paper(rng, (248, 238, 218), (240, 226, 200), 5, 0.1)).convert("RGBA").crop((cx0, cy0, cx1, cy1))
    m = Image.new("L", card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0) + card.size, radius=34, fill=255)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((cx0 + 6, cy0 + 14, cx1 + 6, cy1 + 14), radius=36, fill=(0, 0, 0, 90))
    base = Image.alpha_composite(base, sh.filter(ImageFilter.GaussianBlur(16))); base.paste(card, (cx0, cy0), m)
    d = ImageDraw.Draw(base); mw = cx1 - cx0 - 130
    blocks = [(spec["titulo"], "tinos-700.ttf", 54, 0), (spec["texto"], "tinos-700.ttf", 66, 40)]
    sc, tot = fit(blocks, mw, cy1 - cy0 - 180, None)
    y = cy0 + (cy1 - cy0 - tot) // 2
    y = para(d, spec["titulo"], fnt("tinos-700.ttf", 54 * sc), cx0 + 65, cx1 - 65, y, (120, 90, 60), "center")
    para(d, spec["texto"], fnt("tinos-700.ttf", 66 * sc), cx0 + 65, cx1 - 65, y + 40, (40, 28, 20), "center")
    return base.convert("RGB")


def e9(spec, rng):
    im = Image.fromarray(paper(rng, (244, 236, 218), (236, 224, 198), 5, 0.22)).convert("RGBA"); d = ImageDraw.Draw(im)
    mw = W - 200
    blocks = [(spec["gancho"], "tinos-700.ttf", 78, 0), (spec["ref"], "tinos-700.ttf", 58, 40), (spec["versiculo"], "tinos-700.ttf", 62, 20), (spec["texto"], "tinos-400.ttf", 54, 40)]
    sc, tot = fit(blocks, mw, 1280, None)
    y = 300 + (1280 - tot) // 2
    y0 = y
    y = para(d, spec["gancho"], fnt("tinos-700.ttf", 78 * sc), 100, W - 100, y, (12, 12, 10), "left")
    d.line((100, y0 + int(78 * sc * 1.15), 100 + 360, y0 + int(78 * sc * 1.15)), fill=(70, 160, 60), width=6)   # grifo verde no começo do gancho
    y = para(d, spec["ref"], fnt("tinos-700.ttf", 58 * sc), 100, W - 100, y + 40, (12, 12, 10), "left")
    y = para(d, spec["versiculo"], fnt("tinos-700.ttf", 62 * sc), 100, W - 100, y + 20, (12, 12, 10), "left", LIME + (255,))
    para(d, spec["texto"], fnt("tinos-400.ttf", 54 * sc), 100, W - 100, y + 40, (20, 20, 20), "left", LIME + (255,))
    return im.convert("RGB")



def persp_coeffs(dst, src):
    """Coeficientes PIL (saída->entrada): dst = 4 pontos da página na imagem final, src = 4 cantos do texto plano."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float))


def e6(spec, rng):
    """Bíblia fotografada: foto da página em branco (gerada no Flow/ChatGPT) + texto plano em perspectiva, multiplicado
    sobre o papel (mantém sombras e luz), grifo verde-limão em multiply."""
    bg = Image.open(spec["foto"]).convert("RGB"); bw, bh = bg.size
    q0 = [tuple(p_) for p_ in spec["quad"]]                    # TL, TR, BR, BL na foto original
    if spec.get("flip"):                                       # espelha a foto: a Bíblia passa a ficar inclinada para a esquerda
        bg = bg.transpose(Image.FLIP_LEFT_RIGHT)
        tl, tr, br, bl = q0; q0 = [(bw - tr[0], tr[1]), (bw - tl[0], tl[1]), (bw - bl[0], bl[1]), (bw - br[0], br[1])]
    bg = bg.resize((W, H), Image.LANCZOS); k = W / bw
    g = spec.get("grade")
    if g:                                                      # variação de luz da mesma foto: mult RGB, brilho e gama
        a_ = np.asarray(bg, np.float32) / 255 * np.array(g["rgb"], np.float32); a_ = np.clip(a_ * g.get("brilho", 1.0), 0, 1) ** g.get("gama", 1.0)
        bg = Image.fromarray((a_ * 255).astype(np.uint8))
    quad = [(x * k, y * k) for x, y in q0]
    FW, FH = 760, 1180
    flat = hl = dt = dh = None
    def draw(sc):
        nonlocal flat, hl, dt, dh
        flat = Image.new("L", (FW, FH), 0); hl = Image.new("L", (FW, FH), 0)
        dt, dh = ImageDraw.Draw(flat), ImageDraw.Draw(hl)
        f_h = fnt("tinos-700.ttf", 84 * sc); f_n = fnt("tinos-400.ttf", 34 * sc); f_b = fnt("tinos-700.ttf", 60 * sc); f_r = fnt("tinos-400.ttf", 60 * sc)
        y = 2; dt.text((0, y), spec["titulo"], font=f_h, fill=255); y += int(118 * sc)
        dt.text((0, y + 6), spec["num"], font=f_n, fill=255)
        def run(text, font, x0, y, maxw=FW):
            ws = words_of(text); lines, cur, cw = [], [], 0
            for w, hlt in ws:
                f = f_b if hlt else font; wd = f.getlength(w) + f.getlength(" ")
                if cur and x0 + cw + wd > maxw:
                    lines.append(cur); cur, cw = [], 0
                cur.append((w, hlt)); cw += wd
            if cur: lines.append(cur)
            for ln in lines:
                x = x0; h_ = int(font.size * 1.3)
                for w, hlt in ln:
                    f = f_b if hlt else font
                    if hlt:
                        dh.rounded_rectangle((x - 6, y + 4, x + f.getlength(w) + 6, y + h_ - 2), radius=8, fill=255)
                    dt.text((x, y), w, font=f, fill=255); x += f.getlength(w) + f.getlength(" ")
                y += h_
            return y
        y = run(spec["versiculo"], f_b, 54, y, FW - 6) + 22
        y = run(spec["texto"], f_r, 0, y, FW - 6)
        return y

    sc = spec.get("escala_max", 1.0)
    while True:
        yy = draw(sc)
        if yy <= FH - 8 or sc < 0.5:
            break
        sc -= 0.04
    co = persp_coeffs(quad, [(0, 0), (FW, 0), (FW, FH), (0, FH)])
    warp = lambda m: np.asarray(m.transform((W, H), Image.PERSPECTIVE, tuple(co), Image.BICUBIC).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
    t, hh = warp(flat), warp(hl)
    page = np.asarray(bg, np.float32)
    lime = np.array([196, 244, 110], np.float32) / 255
    out = page * (1 - hh[..., None] * (1 - lime))                       # grifo multiply
    ink = np.array([30, 22, 18], np.float32) / 255
    out = out * (1 - t[..., None] * 0.9 * (1 - ink))                       # tinta multiply
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


ESTILOS = {"E6": e6, "E1": e1, "E2": e2, "E3": e3, "E5": e5, "E8": e8, "E9": e9}


def main(spec_path):
    spec = json.load(open(spec_path, encoding="utf-8"))
    outdir = os.path.join(mf.ROOT, spec["saida"]); os.makedirs(outdir, exist_ok=True)
    name = spec["nome"]; rng = np.random.default_rng(zlib.crc32(name.encode())); DUR = int(spec.get("duracao", 10))
    comp = ESTILOS[spec["estilo"]](spec, rng)
    tmp = tempfile.mkdtemp(); vid, wav = os.path.join(tmp, "v.mp4"), os.path.join(tmp, "a.wav")
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium", vid], stdin=subprocess.PIPE)
    big = np.asarray(comp.resize((int(W * 1.04), int(H * 1.04)), Image.LANCZOS)); BH, BW = big.shape[:2]
    for i in range(FPS * DUR):
        z = 1.0 + 0.03 * i / (FPS * DUR); cw, ch = int(BW / z), int(BH / z); x0, y0 = (BW - cw) // 2, (BH - ch) // 2
        ff.stdin.write(np.asarray(Image.fromarray(big[y0:y0 + ch, x0:x0 + cw]).resize((W, H), Image.BILINEAR)).tobytes())
    ff.stdin.close(); ff.wait()
    musica_louvor.trilha(spec.get("musica", "aurora"), DUR, wav)
    mp4 = os.path.join(outdir, name + ".mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", vid, "-i", wav, "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4], check=True)
    comp.resize((540, 960), Image.LANCZOS).save(os.path.join(outdir, name + "-capa.jpg"), quality=84)
    print(mp4)


if __name__ == "__main__":
    main(sys.argv[1])
