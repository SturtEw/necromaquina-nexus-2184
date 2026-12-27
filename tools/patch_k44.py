# k44 (1.18.3): WebGL padrão; com WebGL o cenário parado não é assado no chão (desenhado ao vivo, sem sumir ao arrastar)
import sys, subprocess, os
p = sys.argv[1] if len(sys.argv) > 1 else 'web/index.html'
s = open(p, encoding='utf-8').read()
a = "      if (!NMB.propsBaked && camStill && statics.length && NMB.key) {"
assert s.count(a) == 1
s = s.replace(a, "      if (!NMB.propsBaked && camStill && statics.length && NMB.key && !(typeof nmGlWant === 'function' && nmGlWant())) {   // k44: no WebGL fica ao vivo")
s = s.replace("const NM_CLIENT_VERSION = '1.18.2';", "const NM_CLIENT_VERSION = '1.18.3';")
open(p, 'w', encoding='utf-8').write(s)
print('k44 ok')
