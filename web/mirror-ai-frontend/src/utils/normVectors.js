// utils/faceVec.ts
import {
  FACE_ALLOWED,
  LEFT_EYE_OUTER,
  RIGHT_EYE_OUTER,
} from "../components/call/detection/points/face_points";
import { POSE_ALLOWED } from "../components/call/detection/points/pose_points";

export function faceVectorFromLandmarks(pts) {
  const lx = pts[LEFT_EYE_OUTER].x;
  const ly = pts[LEFT_EYE_OUTER].y;
  const rx = pts[RIGHT_EYE_OUTER].x;
  const ry = pts[RIGHT_EYE_OUTER].y;

  const cx = (lx + rx) / 2;
  const cy = (ly + ry) / 2;
  const scale = Math.hypot(rx - lx, ry - ly);

  const vec = [];

  for (const idx of FACE_ALLOWED) {
    const x = (pts[idx].x - cx) / scale;
    const y = (pts[idx].y - cy) / scale;
    vec.push(x, y);
  }

  return vec;
}

export function handVectorFromLandmarks(pts) {
  if (!pts || pts.length === 0) return null;

  // kopija (da ne menjamo original)
  const arr = pts.map((p) => [p.x, p.y]);

  // bazna tačka = tačka 0
  const baseX = arr[0][0];
  const baseY = arr[0][1];

  for (let i = 0; i < arr.length; i++) {
    arr[i][0] = arr[i][0] - baseX;
    arr[i][1] = arr[i][1] - baseY;
  }

  // flatten → [x1, y1, x2, y2, ...]
  let flat = arr.flat();

  // max apsolutna vrednost
  const maxVal = Math.max(...flat.map((v) => Math.abs(v))) || 1;

  flat = flat.map((v) => v / maxVal);

  return flat;
}

export function poseVectorFromLandmarks(pts) {
  // pts su već skalarni pikseli

  // rame levo = 11, rame desno = 12
  const lx = pts[11].x;
  const ly = pts[11].y;
  const rx = pts[12].x;
  const ry = pts[12].y;

  const cx = (lx + rx) / 2;
  const cy = (ly + ry) / 2;

  let scale = Math.hypot(rx - lx, ry - ly);
  if (!scale || scale < 1e-6) scale = 1;

  const vec = [];
  for (const idx of POSE_ALLOWED) {
    const p = pts[idx];
    vec.push((p.x - cx) / scale, (p.y - cy) / scale);
  }
  return vec;
}
