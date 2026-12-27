# k42 (1.18.1): WebGL com um único envio de vértices por quadro. O código fica em tools/k41_webgl.js;
# este script troca o bloco k41 já inserido em web/index.html pela versão atual do arquivo e sobe a versão (1.18.1; na 1.18.2 a versão foi trocada à mão para 1.18.2).
import sys, os
p = sys.argv[1] if len(sys.argv) > 1 else 'web/index.html'
h = open(p, encoding='utf-8').read()
s = open(os.path.join(os.path.dirname(__file__), 'k41_webgl.js'), encoding='utf-8').read()
i = h.index("    // ---------- k41 ("); j = h.index("    window.NMG = NMG;\n", i) + len("    window.NMG = NMG;\n")
h = h[:i] + s + h[j:]
h = h.replace("const NM_CLIENT_VERSION = '1.18.0';", "const NM_CLIENT_VERSION = '1.18.1';")
open(p, 'w', encoding='utf-8').write(h); print('k42 ok')
