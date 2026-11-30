# Pipeline Blender → sprites (Necromáquina)

Scripts `bpy` que constroem os modelos estilizados (12 tropas/heróis e 15+ construções nos tiers Lv1/4/7/10), aplicam o passe de detalhe procedural e fazem o bake isométrico na câmera do jogo (ortográfica, 30°).

Carregar no Blender (5.x, EEVEE):

```python
ROOT = r"C:\caminho\para\blender"
NS = {'__name__': 'nm_stylized', 'ROOT': ROOT}
for f in ('nm_kit.py', 'nm_detail.py', 'nm_units.py', 'nm_buildings.py', 'nm_showcase.py', 'nm_bake.py'):
    exec(compile(open(ROOT + '\\' + f, encoding='utf-8').read(), f, 'exec'), NS)
NS['bake_scene'](); NS['MATS_B'] = NS['base_materials']()
NS['showcase_units'](ROOT + r'\vitrine_units.png')       # vitrine
NS['bake_units'](['SCOUT'], tiers=(1, 5, 9))              # bake (2x)
NS['bake_buildings'](['CORE'])
```

Empacotar (fora do Blender, Python 3 + Pillow):

```
python3 nm_pack.py <ROOT>/bake <saida> old_manifest_meta.json
```

O comando gera dois conjuntos:
- `saida/std`: atlas padrão (KB 2), que vai em `web/nm_sprites`;
- `saida/hd`: atlas 2x (KB 4), publicado como o pacote opcional **Dados Extras HD** em `packs/sprites_hd_v1/`.
