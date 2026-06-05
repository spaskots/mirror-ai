// Indeksi su isti kao u MediaPipe FaceMesh-u:
// 33 (desno oko spolja), 263 (levo oko spolja), 1 (vrh nosa),
// 61 (desno usta), 291 (levo usta), 199 (brada)
const IDX = { RE:33, LE:263, NOSE:1, MR:61, ML:291, CHIN:199 };

export function computeGaze(landmarks) {
  if (!landmarks || landmarks.length < 300) return null;

  // Ujednači koordinate u kanvas prostor
  const toPx = (p) => {
    const x =  p.x;
    const y =  p.y;
    const z = (p.z ?? 0); // z ostaje relativan
    return { x: x , y: y , z };
  };

  const RE = toPx(landmarks[IDX.RE]);
  const LE = toPx(landmarks[IDX.LE]);
  const NOSE = toPx(landmarks[IDX.NOSE]);
  const MR = toPx(landmarks[IDX.MR]);
  const ML = toPx(landmarks[IDX.ML]);
  const CH = toPx(landmarks[IDX.CHIN]);

  // Pomoćne tačke
  const midEye = { x:(RE.x+LE.x)/2, y:(RE.y+LE.y)/2 };
  const midMouth = { x:(MR.x+ML.x)/2, y:(MR.y+ML.y)/2 };

  // Mere lica (normalizacija)
  const eyeDist = Math.hypot(LE.x-RE.x, LE.y-RE.y) || 1;
  const faceH   = Math.hypot(CH.x-midEye.x, CH.y-midEye.y) || 1;

  // Heurističke procene uglova:
  // yaw: pomeraj nosa levo/desno u odnosu na sredinu očiju
  let yaw = (NOSE.x - midEye.x) / eyeDist;     // ~[-1..1]
  // pitch: pomeraj nosa gore/dole u odnosu na sredinu usta (negativ je "gore")
  let pitch = (NOSE.y - midMouth.y) / faceH;   // ~[-1..1]
  // roll: nagib linije očiju
  let rollRad = Math.atan2(LE.y - RE.y, LE.x - RE.x);
  let roll = (rollRad * 180) / Math.PI;

  // Skaliraj u stepene (fino podesi po osećaju)
  const YAW_DEG   = yaw * 60;     // levo/desno
  const PITCH_DEG = -pitch * 20;  // gore/dole (minus jer je y+ nadole)
  const ROLL_DEG  = roll;

  // Labela (isti pragovi kao u tvojoj logici)
  let text = 'Looking Forward';
  if (YAW_DEG < -10) text = 'Looking Left';
  else if (YAW_DEG > 10) text = 'Looking Right';
  else if (PITCH_DEG < -10) text = 'Looking Down';
  else if (PITCH_DEG > 10) text = 'Looking Up';

  // Strelica iz nosa – skali vektor u zavisnosti od veličine lica
  const k = eyeDist * 0.4; // dužina strelice
  const p1 = { x: NOSE.x, y: NOSE.y };
  const p2 = { x: NOSE.x + (YAW_DEG/10) * k, y: NOSE.y - (PITCH_DEG/10) * k };

  return {
    xDeg: Number(YAW_DEG.toFixed(2)),
    yDeg: Number(PITCH_DEG.toFixed(2)),
    zDeg: Number(ROLL_DEG.toFixed(2)),
    text,
    p1, p2
  };
}
