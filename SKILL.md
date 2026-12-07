---
name: skill-naama-produto-3d
description: Cria motion 3D de produto no Blender (frasco, embalagem, garrafa) no método do Naamã, com storyboard, luz de referência, DOF real, curvas bezier, prévia no Remotion e render final só após aprovação.
---

# Skill Naamã Produto 3D

Motion comercial 3D de produto feito no Blender, no padrão do projeto "Stronger With You" (perfume Emporio Armani, 9:16, 10s, 5 cenas de 2s, corte seco). Use sempre que o Naamã pedir motion 3D de produto, comercial de perfume, frasco, embalagem ou garrafa no Blender, ou citar esta skill.

Os scripts em `scripts/` e o player em `player/` são o projeto real que funcionou. Use como base e adapte: caminhos, produto, cenas e câmeras.

---

## 1. Regras do Naamã (vieram de correções dele)

**Processo**
- Quatro etapas, cada uma só avança com aprovação dele:
  1. Esboço do storyboard.
  2. Storyboard visual já modelado.
  3. Animação com prévia no player Remotion.
  4. Render final.
- **Nunca renderizar o final sem ele aprovar a prévia.** Antes do final, ofereça as opções de qualidade com o tempo estimado.
- Quando ele pedir só animação, **não mexa na modelagem**: frasco, rótulo, ingredientes, materiais e texturas ficam iguais. Diga isso com clareza, porque abrir o Blender assusta ele.
- Antes de abrir ou usar o Blender, diga em uma linha o que vai fazer ali, por exemplo "só renderizar a animação, o modelo não muda".
- Toda decisão criativa (cores, ingredientes, layout, ângulos) vem dele. Lacuna vira pergunta.
- Pode baixar modelos do Sketchfab sem pedir ("sempre baixe").

**Visual**
- O fundo é infinito: um ciclorama (chão que curva em parede) em degradê da cor da marca. Nunca use cor sólida chapada.
- O vidro é transparente, com reflexos. O líquido também é transparente e reflete o fundo colorido. Nada de vidro leitoso.
- A luz vem por engenharia reversa da foto oficial da campanha. Copie a posição da softbox, a direção das sombras e a mancha de luz no fundo. O HDRI entra só como preenchimento e reflexo.
- Coloque reflexos na borda do vidro com filetes de luz atrás do produto, com light linking para que só o frasco receba essa luz.
- Use o rótulo e as texturas que ele enviar.
- Ingredientes:
  - Ficam atrás do produto, virados para a câmera, mas em perspectiva 3D. Nada chapado.
  - Com tamanhos variados, espalhados, sem ficar enfileirados.
  - Diagramados igual à imagem de referência dele.
- Os ingredientes **orbitam e giram devagar em todas as cenas**. Nunca ficam parados.
- A câmera **nunca fica parada**: órbita lenta nos eixos X e Y em toda cena, mais um leve push-in.
- DOF de câmera real em f/1.2 (f/1.0 em detalhe), com foco no produto e o resto desfocando aos poucos.
- Cena de detalhe é o **produto inteiro próximo da câmera, passando de lado**. Nada de macro numa letra.
- Corte seco entre cenas e nenhum texto no vídeo, porque o texto entra na edição.

**Movimento**
- Todos os keyframes em bezier com curvas do Editor de Curvas dele, sempre com aceleração, desaceleração e física. Presets usados (cubic-bezier):
  - `freio` (.35,0,0,1): speed ramp de entrada.
  - `estalo` (.16,1,.3,1): explosão dos ingredientes.
  - `geo` (.37,0,.33,.98): Geo All Day, deriva contínua.
  - `pico_suave` (.695,0,.29,1).
  - `easy` (1/3,0,2/3,1).
  - `pico` (.825,0,.15,1).
  - `arranque` (1,0,.75,1).
- A explosão dos ingredientes acontece no mesmo frame em que o produto pousa no centro.

---

## 2. Fluxo

1. **Perguntas:** formato, duração, número de cenas, cor do fundo, ingredientes, referências de luz e layout, rótulo e texturas.
2. **Esboço do storyboard** em HTML (cards por cena com tempo, câmera e ação). Aprovar.
3. **Storyboard visual modelado:** rode `cena_produto.py` com `MODE='STORYBOARD'`. Ele gera um still por câmera. Mande uma folha de contato. Aprovar.
4. **Animação:** rode `animar_produto.py`.
   - Primeiro com `TESTE_QUADROS=[...]`, que renderiza só 6 a 8 frames-chave, para conferir.
   - Depois a prévia completa: 34% de resolução, 16 samples, JPEG.
5. **Prévia:** publique o player Remotion (pasta `player/`) com os frames como artefato. Se ele quiser um MP4 da prévia, monte com ffmpeg.
6. **Render final** só depois do "aprovado". Ofereça:
   - Medir 1 frame antes.
   - Versão 2: 1080x1920, 64 samples, adaptive 0.02 e denoiser. Leva cerca de 1h15 no PC dele. É a escolhida até agora.
   - Qualidade máxima: 160 samples, mais de 10h.
7. **Entrega:** puxe os frames, monte o MP4 (`libx264 -crf 16 -preset slow -pix_fmt yuv420p`), confira a folha de contato e envie.

---

## 3. Arquitetura dos scripts

- **`scripts/cena_produto.py`** monta tudo do zero:
  - Limpa a cena.
  - Configura Cycles GPU, Khronos PBR Neutral e unit scale 0.1 (tamanho real).
  - Modela o produto, aplica materiais, rótulo e cards de ingredientes.
  - Cria luzes, mundo, ciclorama e câmeras.
  - Lê `MODE` (`STORYBOARD`, `SWEEP` para testar a rotação do HDRI, ou `BUILD`) e salva o `.blend`.
- **`scripts/animar_produto.py`**:
  - Executa a cena em `BUILD`.
  - Cria os keyframes com as curvas.
  - Adiciona geradores de órbita e giro nos ingredientes e pivôs de órbita nas câmeras.
  - Cria marcadores de câmera para os cortes secos.
  - Salva o `.blend` e renderiza o teste (`TESTE_QUADROS`) ou a prévia.
- **`scripts/render_final.py`**:
  - Abre o `.blend` animado, sem reconstruir nada.
  - Renderiza 1080x1920 em JPEG 95.
  - Retoma se for interrompido (`use_overwrite=False`, `use_placeholder=True`).
- **`player/`**: player Remotion (React 18.3.1 e @remotion/player 4.0.548) que mostra `f/f_0001.jpg`…`f_0300.jpg`. O painel lateral lista as cenas e as curvas. Bundle:
  `npx esbuild app.jsx --bundle --minify --format=iife --define:process.env.NODE_ENV='"production"' --outfile=app.js --jsx=automatic`

Para rodar um script no console Python do Blender:
```
p=r"C:\...\scripts\animar_produto.py"; exec(compile(open(p, encoding="utf-8").read(), p, "exec"))
```
Para rodar só o teste, comece a linha com `TESTE_QUADROS=[20,75,100,115,165,215,280];`. Para a prévia completa, comece com `TESTE_QUADROS=None;`, porque a variável fica salva no console entre execuções.

Render final sem abrir a interface. O Naamã cola isto no `cmd`, e o Blender dele está em `F:\blender\blender.exe`:
```
"F:\blender\blender.exe" -b "C:\...\perfume_3d.blend" -P "C:\...\scripts\render_final.py"
```
O aviso "HIPEW initialization failed" na janela é inofensivo.

---

## 4. Técnicas que funcionaram

- **DOF real:** o Cycles ignora o unit scale no DOF. Com a escala em 0.1, use `aperture_fstop = f_desejado * 0.1`. Sem isso, f/1.2 deixa tudo focado.
  - O foco fica num empty `Foco_Frente_Frasco`, preso a uma âncora com Copy Location e Copy Scale do produto. Assim ele segue a posição sem girar junto.
  - No close, use `escala=0.2` para o rótulo continuar legível.
- **Mundo:** a câmera vê o degradê, e o resto (vidro, reflexos) vê o HDRI. O truque é um Light Path (Is Camera Ray) num Mix Shader. Ligue também a transmissão ao degradê, para o vidro mostrar a cor do fundo.
- **HDRI:** passe por Mapping, depois Environment, depois Gamma 2.2 para dar contraste. Teste a rotação com o modo `SWEEP` (8 ângulos). No perfume, 135° foi o melhor.
- **Cor:** use Khronos PBR Neutral. O AgX lava os vermelhos.
- **Vidro:** Principled com transmissão 1, IOR 1.5 e roughness 0. O líquido leva Volume Absorption clara. Liste o vidro como caustic caster e o ciclorama como receiver (com `hasattr` em `ob` e em `ob.cycles`).
- **Filetes de borda:** duas Area lights retangulares de 0.10 x 3.2 atrás do frasco, invisíveis para a câmera, com `light_linking.receiver_collection` contendo só as malhas do produto.
- **Ingredientes:**
  - São cards: um plano com a foto recortada, Simple Deform Bend e emissão de 0.35. Para espelhar, inverta o UV, nunca use escala negativa, que inverte a luz.
  - Recorte de foto com fundo xadrez "fake": HSV com V>195 e S<30 é fundo. Depois aplique operações morfológicas, preencha buracos e guarde componentes com mais de 5000 px.
- **Órbita e giro contínuos:** use F-modifiers aditivos, não keyframes.
  - FNGENERATOR SIN em x, y e z, com fases diferentes.
  - GENERATOR polinomial linear para girar.
  - Use `use_restricted_range` começando logo depois da explosão, com `blend_in` de 24 frames.
- **Órbita de câmera:** um pivô empty no alvo, com a câmera como filha e `matrix_parent_inverse` igual ao inverso do pivô. Anime a rotação Z e X do pivô com a curva `easy`.
- **Blender 5 (layered actions):** as F-curves vêm de `anim_utils.action_get_channelbag_for_slot(act, ad.action_slot).fcurves`. Handles ficam em FREE e são calculados a partir do cubic-bezier.
- **glTF importado** vem em QUATERNION. Troque `rotation_mode` para XYZ. Guarde os nomes antes de dar join.

---

## 5. Ponte com o PC dele

- Pastas conectadas: `Documents\<projeto>` e `Downloads`.
- **Commit de arquivo:** espere 8 a 10 s depois de escrever e confira o tamanho com `device_list_dir`, porque às vezes sobe a versão antiga. Arquivo stageado acima de 25 MB não sobe.
- **Stage:** no máximo 50 arquivos por chamada.
- **Publicar o artefato:** no máximo 256 arquivos por chamada. Para 300 frames, faça 2 chamadas, a segunda com `slug` e `base_version`. Depois de atualizar, peça para ele recarregar com F5.
- **Controle de tela:**
  - O console fica no workspace Scripting. Cole com ctrl+v e dê Return.
  - `open_application` abre outra instância do Blender. Prefira clicar na existente pela barra de tarefas.
  - As janelas ficam sob `blender.exe`. Peça acesso a ele além do launcher.
- **Sem controle de tela ou shell:** passe a ele o comando `cmd` do render headless e peça que avise quando aparecer "RENDER FINAL PRONTO".
- **Esperas:** use pedaços curtos (até ~200 s) e informe a previsão de término. Ele interrompe esperas longas.

---

## 6. Tempos de referência (GPU dele)

| Etapa | Configuração | Tempo |
|---|---|---|
| Still de storyboard | 50%, 160 spp | ~30 a 60 s |
| Prévia | 34%, 16 spp, 300 frames | ~2,5 s/frame, ~13 min |
| Final (versão 2) | 1080x1920, 64 spp adaptativo + denoise | 10 a 17 s/frame, ~1h15 |

---

## 7. Som

Se ele pedir som, os efeitos vêm só destas fontes:
- Openverse (openverse.org)
- Real SFX (github.com/Clipwing/skills/tree/main/skills/real-sfx)
- Earshot (github.com/Leonxlnx/earshot)
