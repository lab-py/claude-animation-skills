// UNWRITTEN — Episode 001 "What if every human vanished?" — Freebuff video editor scene
// Archived from the editor artifact (revision 13, exported 2026-12-30).
// Revision 13 (3D animation pass): the four 2.5D still shots (Ken Burns on PNG stills)
// were replaced by native 1080x1920 Cycles 3D shots:
//   anim_traffic.mp4, anim_dusk.mp4, anim_overgrown.mp4, anim_rooftop_wide.mp4
// They are 60 fps boomerang clips (24 fps forward render + reverse, minterpolated to 60 fps)
// slowed down in the timeline; all timings, audio, subtitles and the 82.0 s loop are unchanged.
const W = 1080;
const H = 1920;
const IVORY = "#F2F0EA";
const ORANGE = "#FF8A2B";

function Sub({ s, e, txt, hi = [] }: { s: number; e: number; txt: string; hi?: number[][] }) {
  return (
    <text id="hngln0" x={64} y={1470} width={952} height={180} fontFamily="Inter" fontSize={46} fontWeight={700} color={IVORY} textAlign="center" textBaseline="bottom" leading={1.2} start={s} end={e}>
      {txt}
      <shadow id="rnx3a5" color="#000000" blur={20} offsetX={0} offsetY={4} />
      {hi.map(([a, b]) => (
        <textRange id="v0mqz5" start={a} end={b} color={ORANGE} />
      ))}
    </text>
  );
}

export default function Video() {
  return (
    <stage id="v06ofe">
      <scene id="eiq6y7" name="EP 001" width={W} height={H} fill="#07090D">
        <audio id="bmpkmc" src="mix.wav" start={0} end={82} />

        <video id="f0yl8a" src="guide_loop_hd.mp4" start={0} end={2} sourceIn={0} sourceOut={2} x={0} y={0} width={W} height={H} />

        <rect id="fs4pwc" x={0} y={0} width={W} height={H} fill="#07090D" opacity={0.30} start={0.2} end={1.9}>
          <animation id="jim689" type="fade" phase="in" duration={0.3} />
          <animation id="g0s5cc" type="fade" phase="out" duration={0.25} />
        </rect>
        <group id="gjk3ty" x={0} y={0} start={0.24} end={1.88}>
          <rect id="lu1ojs" x={462} y={330} width={156} height={5} fill={ORANGE} />
          <text id="y3onfy" x={70} y={372} width={940} fontFamily="Anton" fontSize={124} fontWeight={400} color={IVORY} textAlign="center" leading={1.02} letterSpacing={2}>
            {"WHAT IF\nEVERY HUMAN\nVANISHED?"}
            <textRange id="clydpb" start={23} color={ORANGE} />
            <shadow id="rdxhl6" color="#07090D" blur={22} offsetX={0} offsetY={6} />
            <animation id="x9bxaf" type="slideUp" duration={0.4} />
            <animation id="n4db30" type="fade" phase="out" duration={0.22} />
          </text>
        </group>

        <video id="yn8trk" src="ethan_door.mp4" start={2} end={4.5} sourceIn={0} sourceOut={2.5} x={0} y={0} width={W} height={H} />

        <video id="hoynht" src="guide_present.mp4" start={4.5} end={5.87} playbackRate={0.9} x={0} y={0} width={W} height={H} />
        <video id="cszzmd" src="anim_traffic.mp4" start={5.87} end={14.60} playbackRate={0.355} x={0} y={0} width={W} height={H} />
        <video id="l1hh4o" src="phone_call.mp4" start={14.60} end={16.42} playbackRate={0.55} x={0} y={0} width={W} height={H} />
        <video id="mn6dj7" src="anim_dusk.mp4" start={16.42} end={20.90} playbackRate={0.625} x={0} y={0} width={W} height={H} />
        <video id="qahfgn" src="anim_traffic.mp4" start={20.90} end={27.70} sourceIn={0.30} playbackRate={0.41} x={0} y={0} width={W} height={H} />
        <video id="j13mwi" src="guide_present.mp4" start={27.70} end={29.08} playbackRate={0.9} x={0} y={0} width={W} height={H} />
        <video id="c2adt0" src="anim_dusk.mp4" start={29.08} end={34.40} sourceIn={0.05} playbackRate={0.515} x={0} y={0} width={W} height={H} />
        <video id="w50nd6" src="anim_overgrown.mp4" start={34.40} end={37.20} sourceIn={0.03} playbackRate={0.96} x={0} y={0} width={W} height={H} />
        <video id="dhtltb" src="guide_present.mp4" start={37.20} end={39.28} playbackRate={0.6} x={0} y={0} width={W} height={H} />
        <video id="yx8fgj" src="anim_overgrown.mp4" start={39.28} end={44.90} sourceIn={0.04} playbackRate={0.49} x={0} y={0} width={W} height={H} />
        <video id="ng0xv7" src="dog_hope.mp4" start={44.90} end={47.40} playbackRate={0.8} x={0} y={0} width={W} height={H} />
        <video id="xympl7" src="dog_hope.mp4" start={47.40} end={50.60} sourceIn={0.8} playbackRate={0.375} x={0} y={0} width={W} height={H} />
        <video id="njc9nj" src="dog_hope.mp4" start={50.60} end={52.60} sourceIn={1.3} playbackRate={0.35} x={0} y={0} width={W} height={H} />
        <video id="md6ru8" src="anim_overgrown.mp4" start={52.60} end={58.20} sourceIn={0.06} playbackRate={0.49} x={0} y={0} width={W} height={H} />
        <video id="n61c68" src="guide_present.mp4" start={58.20} end={59.70} playbackRate={0.833} x={0} y={0} width={W} height={H} />
        <video id="eph6et" src="anim_overgrown.mp4" start={59.70} end={65.60} sourceIn={0.02} playbackRate={0.468} x={0} y={0} width={W} height={H} />
        <video id="hhfb03" src="rooftop.mp4" start={65.60} end={68.10} playbackRate={0.8} x={0} y={0} width={W} height={H} />
        <video id="fkh7s8" src="anim_rooftop_wide.mp4" start={68.10} end={78.00} playbackRate={0.385} x={0} y={0} width={W} height={H} />
        <video id="gwwky9" src="guide_loop_hd.mp4" start={78.00} end={80.00} sourceIn={0} sourceOut={2} x={0} y={0} width={W} height={H} />
        <video id="aeqlu6" src="guide_loop_hd.mp4" start={80.00} end={82.00} sourceIn={0} sourceOut={2} x={0} y={0} width={W} height={H} />

        <Sub s={1.70} e={6.20} txt={"At 7:42 AM, Ethan Carter woke up expecting an ordinary day."} hi={[[3, 10]]} />
        <Sub s={6.25} e={11.65} txt={"But when he stepped outside, every human being on Earth was gone."} hi={[[60, 64]]} />
        <Sub s={12.05} e={14.55} txt={"Hello? Is anyone there?"} />
        <Sub s={17.00} e={20.45} txt={"Lily, please pick up. Where are you?"} hi={[[0, 4]]} />
        <Sub s={20.95} e={24.95} txt={"At first, he thought it was an evacuation."} hi={[[31, 41]]} />
        <Sub s={24.98} e={28.85} txt={"He checked the streets, the stores, the emergency broadcasts."} hi={[[40, 60]]} />
        <Sub s={28.88} e={30.28} txt={"Nothing. No one answered."} hi={[[0, 7]]} />
        <Sub s={30.65} e={33.60} txt={"Without people maintaining power grids, water, and transportation,"} hi={[[27, 38]]} />
        <Sub s={33.62} e={36.95} txt={"modern civilization would break down."} hi={[[26, 36]]} />
        <Sub s={37.00} e={39.55} txt={"Some systems might continue automatically."} hi={[[28, 41]]} />
        <Sub s={39.60} e={41.85} txt={"Others would fail with time."} hi={[[13, 17]]} />
        <Sub s={42.52} e={44.62} txt={"This can't be happening…"} hi={[[14, 23]]} />
        <Sub s={45.15} e={47.35} txt={"For the first time since waking up,"} hi={[[8, 18]]} />
        <Sub s={47.38} e={50.15} txt={"Ethan found something alive waiting for him."} hi={[[22, 27]]} />
        <Sub s={50.50} e={52.48} txt={"Hey… you're still here."} hi={[[12, 22]]} />
        <Sub s={53.05} e={56.20} txt={"Days would pass. Then months."} hi={[[0, 4], [22, 28]]} />
        <Sub s={56.25} e={59.15} txt={"Nature would slowly reclaim abandoned spaces."} hi={[[20, 27]]} />
        <Sub s={59.22} e={62.85} txt={"Buildings would decay, wildlife would explore new territories,"} hi={[[16, 21]]} />
        <Sub s={62.88} e={65.60} txt={"and human infrastructure would disappear."} hi={[[31, 40]]} />
        <Sub s={66.30} e={67.95} txt={"If I'm really the last human…"} hi={[[18, 28]]} />
        <Sub s={67.98} e={70.42} txt={"what happens when I'm gone too?"} hi={[[22, 26]]} />
        <Sub s={70.95} e={73.05} txt={"Perhaps the greatest mystery"} hi={[[12, 28]]} />
        <Sub s={73.08} e={76.05} txt={"isn't what happens when humanity disappears…"} hi={[[33, 43]]} />
        <Sub s={76.10} e={77.95} txt={"but what happens to the world after us."} hi={[[30, 38]]} />
      </scene>
    </stage>
  );
}
