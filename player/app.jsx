import React, {useEffect, useMemo, useState} from 'react';
import {createRoot} from 'react-dom/client';
import {Player} from '@remotion/player';
import {AbsoluteFill, useCurrentFrame} from 'remotion';

const TOTAL = 300, FPS = 30;
const CENAS = ['1 · Entrada + explosão', '2 · Detalhe na letra', '3 · Levita e gira', '4 · Contra-plongée', '5 · Frame herói'];
const src = (f) => `f/f_${String(f + 1).padStart(4, '0')}.jpg`;

const Previa = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#120102'}}>
      <img src={src(frame)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </AbsoluteFill>
  );
};

const App = () => {
  const [carregados, setCarregados] = useState(0);
  const [cena, setCena] = useState(0);
  const ref = React.useRef(null);
  useEffect(() => {
    let n = 0;
    for (let i = 0; i < TOTAL; i++) {
      const im = new Image();
      im.onload = im.onerror = () => { n++; setCarregados(n); };
      im.src = src(i);
    }
  }, []);
  useEffect(() => {
    const p = ref.current;
    if (!p) return;
    const fn = (e) => setCena(Math.min(4, Math.floor(e.detail.frame / 60)));
    p.addEventListener('frameupdate', fn);
    return () => p.removeEventListener('frameupdate', fn);
  }, [carregados === TOTAL]);
  const pronto = carregados === TOTAL;
  return (
    <div className="wrap">
      <div className="stage">
        {pronto ? (
          <Player ref={ref} component={Previa} durationInFrames={TOTAL} fps={FPS}
            compositionWidth={367} compositionHeight={652}
            style={{width: '100%', aspectRatio: '9 / 16'}} controls loop autoPlay clickToPlay />
        ) : (
          <div className="load">Carregando quadros {carregados}/{TOTAL}</div>
        )}
      </div>
      <aside className="info">
        <h1>Prévia do movimento</h1>
        <p className="mut">Stronger With You Parfum · 9:16 · 10s · 30 fps · 5 cenas de 2s, corte seco</p>
        <ol>{CENAS.map((c, i) => <li key={i} className={i === cena ? 'on' : ''}>{c}</li>)}</ol>
        <h2>Curvas do Editor de Curvas</h2>
        <ul className="curvas">
          <li><b>Freio longo</b> entrada e giro do frasco (speed ramp)</li>
          <li><b>Estalo</b> explosão dos ingredientes no pouso</li>
          <li><b>Geo All Day</b> afastamento e crescimento lentos</li>
          <li><b>Pico suave</b> aproximação de câmera em cada cena</li>
          <li><b>Easy Ease</b> giros do frasco entre os cortes</li>
        </ul>
        <p className="mut">Prévia em baixa qualidade (34% e 12 amostras) só para aprovar o movimento. O render final em alta só depois da sua aprovação.</p>
      </aside>
    </div>
  );
};

createRoot(document.getElementById('root')).render(<App />);
